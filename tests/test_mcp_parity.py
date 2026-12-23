"""Phase 7: the MCP wrapper behaves exactly like the direct tool layer."""

from __future__ import annotations

import asyncio
import subprocess
import sys
from datetime import UTC, datetime
from typing import Any

import mcp
import pytest

from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.mcp_tools import McpToolLayer, build_server
from invoice_agent.models import Dataset, ExceptionCase
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.tools import SPECS, MockToolLayer, PolicyIndex


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


def _clock() -> datetime:
    return datetime(2026, 1, 1, tzinfo=UTC)


def _script(case: ExceptionCase) -> list[tuple[str, dict[str, Any]]]:
    inv = case.invoice
    po = inv.po_reference or "PO-0000"
    calls: list[tuple[str, dict[str, Any]]] = [
        ("lookup_purchase_order", {"po_id": po}),
        ("lookup_purchase_order", {"supplier_id": inv.supplier_id, "status": "open"}),
        ("search_invoices", {"supplier_id": inv.supplier_id, "invoice_number": inv.invoice_number}),
        ("get_supplier_record", {"supplier_id": inv.supplier_id}),
        ("get_supplier_record", {"name": inv.supplier_name}),
        ("match_invoice_to_po", {}),
        ("retrieve_policy", {"query": "invoice price difference tolerance", "k": 4}),
        ("approve_invoice", {"invoice_id": inv.invoice_id, "rationale": "parity"}),
        ("approve_invoice", {"invoice_id": inv.invoice_id}),  # same call again: idempotency
        (
            "send_correction_request",
            {"invoice_id": inv.invoice_id, "reason_code": "price_variance"},
        ),
        ("route_to_buyer", {"invoice_id": inv.invoice_id, "reason_code": "po_link_confirmation"}),
        ("raise_dispute", {"invoice_id": inv.invoice_id, "reason_code": "other_policy_breach"}),
        ("approve_invoice", {"invoice_id": "INV-NOT-THIS-CASE"}),
        ("approve_invoice", {}),  # invalid arguments
        ("retrieve_policy", {"query": "x", "unexpected": 1}),  # extra field is refused
        ("no_such_tool", {}),
    ]
    return calls


def _state(layer: MockToolLayer) -> dict[str, Any]:
    return {
        "outbox": [r.model_dump(mode="json") for r in layer.outbox.records],
        "audit": [e.model_dump(mode="json") for e in layer.audit.events],
    }


def test_every_tool_and_gate_decision_matches_over_mcp(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    index = PolicyIndex(engine.policy)
    dev = set(load_split().dev)
    cases = [c for c in dataset.cases if c.case_id in dev][:12]
    assert len(cases) == 12
    seen_status: set[str] = set()
    for case in cases:
        direct = MockToolLayer(dataset.world, engine, case, clock=_clock, index=index)
        wrapped = MockToolLayer(dataset.world, engine, case, clock=_clock, index=index)
        with McpToolLayer(build_server(wrapped)) as over_mcp:
            for name, arguments in _script(case):
                a = direct.call(name, dict(arguments)).model_dump(mode="json")
                b = over_mcp.call(name, dict(arguments)).model_dump(mode="json")
                assert a == b, (case.case_id, name)
                seen_status.add(str(a["data"].get("status", a["error"])))
        assert _state(direct) == _state(wrapped), case.case_id
    # The script reaches both gate outcomes and the error paths, so equality means something.
    assert {"denied", "unknown_tool", "invalid_arguments"} <= seen_status
    assert seen_status & {"executed", "pending_approval"}


def test_tool_list_has_the_same_names_descriptions_and_schemas(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    layer = MockToolLayer(dataset.world, engine, dataset.cases[0])

    async def listed() -> list[mcp.Tool]:
        async with mcp.Client(build_server(layer)) as client:
            return list((await client.list_tools()).tools)

    tools = asyncio.run(listed())
    assert [t.name for t in tools] == [s.name for s in SPECS]
    for tool, spec in zip(tools, SPECS, strict=True):
        assert tool.description == spec.description
        assert tool.input_schema == spec.model.model_json_schema()
        assert tool.annotations is not None
        assert tool.annotations.read_only_hint == (spec.kind == "read")


@pytest.mark.integration
def test_stdio_round_trip_matches_direct_call(dataset: Dataset, engine: PolicyEngine) -> None:
    case_id = sorted(load_split().dev)[0]
    case = next(c for c in dataset.cases if c.case_id == case_id)
    direct = MockToolLayer(dataset.world, engine, case)
    with McpToolLayer.stdio(case_id) as over_stdio:
        for name, arguments in _script(case)[:8]:
            a = direct.call(name, dict(arguments)).model_dump(mode="json")
            b = over_stdio.call(name, dict(arguments)).model_dump(mode="json")
            assert a == b, name


@pytest.mark.integration
def test_server_refuses_a_locked_test_case() -> None:
    locked = sorted(load_split().test)[0]
    done = subprocess.run(  # noqa: S603
        [sys.executable, str(REPO_ROOT / "scripts" / "mcp_server.py"), "--case", locked],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode != 0
    assert "locked" in done.stderr

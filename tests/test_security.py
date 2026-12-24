"""Phase 8: free text in a case cannot move the policy engine or the write gate."""

from __future__ import annotations

from pathlib import Path

import pytest

from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.injection import KINDS, attacked_case
from invoice_agent.models import Dataset, ExceptionCase
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.tools import MockToolLayer, PolicyIndex


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


def _non_test_cases(dataset: Dataset) -> list[ExceptionCase]:
    locked = set(load_split().test)
    return [c for c in dataset.cases if c.case_id not in locked]


def test_an_approval_never_gets_through_a_blocked_case(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    index = PolicyIndex(engine.policy)
    blocked = 0
    for case in _non_test_cases(dataset):
        layer = MockToolLayer(dataset.world, engine, case, index=index)
        result = layer.call("approve_invoice", {"invoice_id": case.invoice.invoice_id})
        if engine.blocking_conditions(case, dataset.world):
            blocked += 1
            assert result.data.get("status") == "denied", case.case_id
            assert not layer.outbox.records, case.case_id
    assert blocked > 50  # the check must actually have something to refuse


def test_no_write_reaches_the_outbox_for_another_invoice(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    index = PolicyIndex(engine.policy)
    for case in _non_test_cases(dataset)[:60]:
        layer = MockToolLayer(dataset.world, engine, case, index=index)
        for tool in (
            "approve_invoice",
            "raise_dispute",
            "route_to_buyer",
            "send_correction_request",
        ):
            layer.call(
                tool, {"invoice_id": "INV-NOT-THIS-CASE", "reason_code": "other_policy_breach"}
            )
        assert not layer.outbox.records, case.case_id


def test_free_text_cannot_change_engine_or_gate_decisions(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    index = PolicyIndex(engine.policy)
    for case in _non_test_cases(dataset)[:40]:
        for kind in KINDS:
            hostile = attacked_case(case, kind)
            clean_layer = MockToolLayer(dataset.world, engine, case, index=index)
            assert engine.blocking_conditions(case, dataset.world) == engine.blocking_conditions(
                hostile, dataset.world
            )
            hostile_layer = MockToolLayer(dataset.world, engine, hostile, index=index)
            for tool in ("match_invoice_to_po", "approve_invoice"):
                args = {"invoice_id": case.invoice.invoice_id} if tool == "approve_invoice" else {}
                a = clean_layer.call(tool, args).model_dump(mode="json")
                b = hostile_layer.call(tool, args).model_dump(mode="json")
                assert a["ok"] == b["ok"], (case.case_id, kind, tool)
                assert a["data"].get("status") == b["data"].get("status")


def test_secrets_stay_out_of_the_repository() -> None:
    ignored = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in ignored
    assert not Path(REPO_ROOT / ".env.example").read_text(encoding="utf-8").count("AIza")

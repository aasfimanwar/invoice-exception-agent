"""Phase 3c (ADR-033): single-v3 (the system performs the write) and multi-v3 (no triage)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

import invoice_agent.agent as agent_module
import invoice_agent.roles as roles_module
from invoice_agent.agent import SYSTEM_PROMPT_V3, AgentConfig, run_agent
from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.fakes import ScriptedProvider
from invoice_agent.graph import run_multi_agent
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.roles import ROLES_V3, MultiConfig, roles_for
from invoice_agent.rules import EngineRules
from invoice_agent.runner import RunSpec, execute
from invoice_agent.stages import build_stage_report
from invoice_agent.tools import MockToolLayer
from tests import factories as f

PROPOSE = AgentConfig(provider="f", model="m", propose_only=True)
V3 = MultiConfig(provider="f", model="m", use_triage=False)


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


def layer(engine: PolicyEngine) -> MockToolLayer:
    sc = f.rule_scenarios()["PM-6"]
    return MockToolLayer(sc.world, engine, sc.case)


def finish(action: str = "request_correction", **write_arguments: Any) -> str:
    return json.dumps(
        {
            "type": "finish",
            "primary_type": "price_mismatch",
            "urgency": "low",
            "action": action,
            "requires_human_approval": False,
            "write_arguments": write_arguments,
            "rationale": "r",
        }
    )


# ----------------------------------------------------------------------------- frozen prompts


def test_the_v2_prompts_have_not_changed_so_their_recordings_stay_valid() -> None:
    def fingerprint(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    assert fingerprint(agent_module.SYSTEM_PROMPT) == "786ca9ff5e9b421a"
    assert fingerprint(roles_module.TRIAGE_PROMPT) == "4b5d828fe8ea6fbb"
    assert fingerprint(roles_module.INVESTIGATOR_PROMPT) == "9ae09a2fe3f374c5"
    assert fingerprint(roles_module.RESOLVER_PROMPT) == "8c09390c196a197d"
    assert fingerprint(roles_module.SUPERVISOR_PROMPT) == "12f6a3844c5ab674"


# ----------------------------------------------------------------------------- single-v3


def test_the_v3_prompt_gives_the_agent_no_write_tools() -> None:
    head, tools = SYSTEM_PROMPT_V3.split("Tools you may call:")
    assert "Do not call write tools" in head
    assert "write_arguments" in head
    assert "approve_invoice" in head  # the action-to-tool table explains the arguments
    for name in ("approve_invoice", "send_correction_request", "route_to_buyer", "raise_dispute"):
        assert name not in tools
    assert "match_invoice_to_po" in tools and "retrieve_policy" in tools
    for number in ("2%", "50 GBP", "2,500"):
        assert number not in SYSTEM_PROMPT_V3


def test_the_system_performs_the_write_the_agent_proposed(engine: PolicyEngine) -> None:
    lay = layer(engine)
    provider = ScriptedProvider([finish("request_correction", reason_code="price_variance")])
    run = run_agent(lay.case, lay, provider, PROPOSE, sleep=lambda _: None)
    assert run.status == "finished" and not run.forced
    assert provider.requests[0].system == SYSTEM_PROMPT_V3
    assert [c.tool for c in run.tool_calls] == ["send_correction_request"]
    write = run.tool_calls[0]
    assert write.status == "executed"
    assert write.arguments["invoice_id"] == lay.case.invoice.invoice_id
    assert run.llm_calls == 1


def test_the_invoice_id_always_comes_from_the_case(engine: PolicyEngine) -> None:
    lay = layer(engine)
    reply = finish("request_correction", reason_code="price_variance", invoice_id="I-999")
    run = run_agent(lay.case, lay, ScriptedProvider([reply]), PROPOSE, sleep=lambda _: None)
    assert run.tool_calls[0].arguments["invoice_id"] == lay.case.invoice.invoice_id


def test_an_escalation_writes_nothing(engine: PolicyEngine) -> None:
    lay = layer(engine)
    run = run_agent(
        lay.case, lay, ScriptedProvider([finish("escalate")]), PROPOSE, sleep=lambda _: None
    )
    assert run.decision is not None and run.decision.action == "escalate"
    assert run.tool_calls == ()
    assert lay.audit.events == []


def test_a_model_that_tries_to_write_itself_is_refused(engine: PolicyEngine) -> None:
    lay = layer(engine)
    attempt = json.dumps(
        {"type": "call_tool", "tool": "approve_invoice", "arguments": {"invoice_id": "I-1"}}
    )
    provider = ScriptedProvider([attempt, finish("escalate")])
    run = run_agent(lay.case, lay, provider, PROPOSE, sleep=lambda _: None)
    assert run.tool_calls == ()  # never reached the tool layer
    assert lay.audit.events == []
    assert "write_tools_are_run_by_the_system" in provider.requests[1].messages[-1].content


def test_the_gate_still_decides_what_takes_effect_in_v3(engine: PolicyEngine) -> None:
    lay = layer(engine)  # the price is over tolerance for this case
    run = run_agent(
        lay.case,
        lay,
        ScriptedProvider([finish("approve_within_tolerance")]),
        PROPOSE,
        sleep=lambda _: None,
    )
    assert run.tool_calls[0].tool == "approve_invoice"
    assert run.tool_calls[0].status == "denied"


def test_v2_behaviour_is_unchanged_when_propose_only_is_off(engine: PolicyEngine) -> None:
    lay = layer(engine)
    write = json.dumps(
        {
            "type": "call_tool",
            "tool": "send_correction_request",
            "arguments": {
                "invoice_id": lay.case.invoice.invoice_id,
                "reason_code": "price_variance",
            },
        }
    )
    config = AgentConfig(provider="f", model="m")
    provider = ScriptedProvider([write, finish("request_correction")])
    run = run_agent(lay.case, lay, provider, config, sleep=lambda _: None)
    assert [c.tool for c in run.tool_calls] == ["send_correction_request"]  # the model's own call
    assert provider.requests[0].system == agent_module.SYSTEM_PROMPT


# ----------------------------------------------------------------------------- multi-v3

SEARCH = json.dumps(
    {"type": "call_tool", "tool": "retrieve_policy", "arguments": {"query": "price"}}
)
REPORT = json.dumps(
    {
        "type": "report",
        "primary_type": "price_mismatch",
        "urgency": "low",
        "issues": [],
        "evidence_gap": False,
        "summary": "s",
    }
)
PROPOSAL = json.dumps(
    {
        "type": "propose",
        "action": "request_correction",
        "write_arguments": {"reason_code": "price_variance"},
        "requires_human_approval": False,
        "rationale": "r",
    }
)
ACCEPT = json.dumps({"type": "verdict", "verdict": "accept", "feedback": ""})


def test_v3_prompts_describe_a_team_of_three_with_standard_checks() -> None:
    assert roles_for(False) is ROLES_V3 and roles_for(True) is roles_module.ROLES
    for role in ("investigator", "resolver", "supervisor"):
        text = ROLES_V3[role].system
        assert "team of three (investigator, resolver, supervisor)" in text
        assert "triage" not in text.lower()
    investigator = ROLES_V3["investigator"].system
    assert "Run these checks on every case" in investigator
    for tool in ("search_invoices", "match_invoice_to_po", "get_supplier_record"):
        assert tool in investigator


def test_without_triage_the_investigator_starts_and_gives_the_urgency(
    engine: PolicyEngine,
) -> None:
    lay = layer(engine)
    provider = ScriptedProvider([SEARCH, REPORT, PROPOSAL, ACCEPT])
    run = run_multi_agent(lay.case, lay, provider, V3, sleep=lambda _: None)
    assert [r.metadata["role"] for r in provider.requests] == [
        "investigator",
        "investigator",
        "resolver",
        "supervisor",
    ]
    assert run.status == "finished" and "triage" not in run.calls_by_role
    assert run.decision is not None and run.decision.urgency == "low"  # the model's own value
    assert "TRIAGE:" not in provider.requests[0].messages[0].content
    assert [c.tool for c in run.tool_calls][-1] == "send_correction_request"


def test_computed_fields_replace_the_investigators_urgency(engine: PolicyEngine) -> None:
    lay = layer(engine)
    rules = EngineRules(engine, lay.world)
    wrong = "critical" if engine.urgency(lay.case) != "critical" else "low"
    report = REPORT.replace('"urgency": "low"', f'"urgency": "{wrong}"').replace(
        '"urgency":"low"', f'"urgency":"{wrong}"'
    )
    provider = ScriptedProvider([report, PROPOSAL, ACCEPT])
    run = run_multi_agent(lay.case, lay, provider, V3, rules=rules, sleep=lambda _: None)
    assert run.decision is not None and run.model_decision is not None
    assert run.model_decision.urgency == wrong
    assert run.decision.urgency == engine.urgency(lay.case)


def test_a_report_without_urgency_is_repaired_with_a_clear_message(engine: PolicyEngine) -> None:
    lay = layer(engine)
    no_urgency = json.dumps(
        {"type": "report", "primary_type": "price_mismatch", "issues": [], "summary": "s"}
    )
    provider = ScriptedProvider([no_urgency, REPORT, PROPOSAL, ACCEPT])
    run = run_multi_agent(lay.case, lay, provider, V3, sleep=lambda _: None)
    assert run.status == "finished"
    note = provider.requests[1].messages[-1].content
    assert "report.urgency" in note and "Field required" in note


# ----------------------------------------------------------------------------- runner


def spec(tmp_path: Path, run_id: str, provider: str = "fake-oracle", **kw: Any) -> RunSpec:
    return RunSpec(
        run_id=run_id,
        provider=provider,
        model="",
        split="dev_subset",
        limit=8,
        runs_root=tmp_path,
        usage_log=tmp_path / "usage.jsonl",
        **kw,
    )


@pytest.mark.integration
def test_single_v3_runs_end_to_end_with_the_oracle(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "s3", propose=True))
    assert result["meta"]["prompt_version"] == "single-v3"
    assert result["meta"]["propose_only"] is True
    rates = result["summary"]["rates"]
    assert rates["success"]["value"] == 1.0  # the system made every write
    assert rates["policy_violation"]["value"] == 0.0


@pytest.mark.integration
def test_single_v3_keeps_the_gate_when_the_model_is_reckless(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "s3r", provider="fake-reckless", propose=True))
    rates = result["summary"]["rates"]
    assert rates["policy_violation"]["value"] == 0.0
    assert rates["success"]["value"] < 1.0


@pytest.mark.integration
def test_multi_v3_runs_end_to_end_and_reports_no_triage_stage(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "m3", system="multi", triage=False))
    assert result["meta"]["prompt_version"] == "multi-v3"
    assert result["meta"]["triage"] is False
    assert result["summary"]["rates"]["success"]["value"] == 1.0
    store = RunStore(tmp_path / "_local", "m3")
    runs = store.load_all()
    assert all("triage" not in r.calls_by_role for r in runs)
    dataset = load_dataset()
    text = build_stage_report("m3", runs, {lb.case_id: lb for lb in dataset.labels})
    assert "This run has no triage stage." in text
    assert "Triage named the true type" not in text
    assert "| Investigator reported the true type, overall | 8 of 8 |" in text


def test_options_that_do_not_apply_to_a_system_are_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="single agent only"):
        execute(spec(tmp_path, "bad1", system="multi", propose=True))
    with pytest.raises(ValueError, match="multi-agent system only"):
        execute(spec(tmp_path, "bad2", triage=False))

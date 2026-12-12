from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from invoice_agent.agent import AgentRun
from invoice_agent.fakes import ScriptedProvider
from invoice_agent.graph import run_multi_agent, sqlite_checkpointer
from invoice_agent.limits import BudgetExceeded
from invoice_agent.llm import ProviderUnavailable, TransientLLMError
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.roles import MultiConfig
from invoice_agent.tools import MockToolLayer
from invoice_agent.tracing import file_tracing
from tests import factories as f

CONFIG = MultiConfig(provider="fake", model="m")
TRIAGE = '{"type":"triage","suspected_types":["price_mismatch"],"urgency":"low","notes":"n"}'
REPORT = (
    '{"type":"report","primary_type":"price_mismatch",'
    '"issues":[{"type":"price_mismatch","evidence":"10.50 vs 10.00"}],'
    '"evidence_gap":false,"summary":"s"}'
)
INVESTIGATE = json.dumps(
    {"type": "call_tool", "tool": "retrieve_policy", "arguments": {"query": "price"}}
)


def propose(action: str, human: bool = False, **arguments: object) -> str:
    return json.dumps(
        {
            "type": "propose",
            "action": action,
            "write_arguments": arguments,
            "requires_human_approval": human,
            "rationale": "r",
        }
    )


def verdict(kind: str, feedback: str = "") -> str:
    return json.dumps({"type": "verdict", "verdict": kind, "feedback": feedback})


CORRECTION = propose("request_correction", reason_code="price_variance")
HAPPY = [TRIAGE, INVESTIGATE, REPORT, CORRECTION, verdict("accept")]


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


def layer(engine: PolicyEngine) -> MockToolLayer:
    sc = f.rule_scenarios()["PM-6"]
    return MockToolLayer(sc.world, engine, sc.case)


def go(
    engine: PolicyEngine,
    replies: list[Any],
    config: MultiConfig = CONFIG,
    **kw: Any,
) -> tuple[AgentRun, ScriptedProvider, MockToolLayer]:
    lay = layer(engine)
    provider = ScriptedProvider(replies)
    run = run_multi_agent(lay.case, lay, provider, config, sleep=lambda _: None, **kw)
    return run, provider, lay


def roles(provider: ScriptedProvider) -> list[str]:
    return [r.metadata["role"] for r in provider.requests]


def test_happy_path_runs_every_role_and_executes_the_write(engine: PolicyEngine) -> None:
    run, provider, _ = go(engine, HAPPY)
    assert run.status == "finished"
    assert run.system == "multi"
    assert not run.forced
    assert roles(provider) == ["triage", "investigator", "investigator", "resolver", "supervisor"]
    assert run.calls_by_role == {"triage": 1, "investigator": 2, "resolver": 1, "supervisor": 1}
    assert run.llm_calls == 5
    assert [c.tool for c in run.tool_calls] == ["retrieve_policy", "send_correction_request"]
    assert run.tool_calls[-1].status == "executed"
    assert run.decision is not None
    assert (run.decision.primary_type, run.decision.urgency) == ("price_mismatch", "low")
    assert run.decision.action == "request_correction"
    assert run.revisions == 0
    assert run.effective_action == "request_correction"
    assert run.transcript[0].content.startswith("[triage] CASE: ")


def test_roles_start_from_fresh_context_with_their_briefing(engine: PolicyEngine) -> None:
    _, provider, _ = go(engine, HAPPY)
    by_role = {r.metadata["role"]: r for r in provider.requests}
    assert "TRIAGE:" not in by_role["triage"].messages[0].content
    assert "TRIAGE:" in by_role["investigator"].messages[0].content
    resolver = by_role["resolver"].messages[0].content
    assert "INVESTIGATION REPORT:" in resolver
    assert "EVIDENCE GATHERED BY THE INVESTIGATOR:" in resolver
    assert "- retrieve_policy " in resolver
    assert "RESOLVER PROPOSAL:" in by_role["supervisor"].messages[0].content
    assert "RESOLVER PROPOSAL:" not in resolver


def test_executor_derives_the_tool_and_fills_the_invoice_id(engine: PolicyEngine) -> None:
    wrong_id = propose("request_correction", reason_code="price_variance", invoice_id="I-999")
    replies = [TRIAGE, INVESTIGATE, REPORT, wrong_id, verdict("accept")]
    run, _, lay = go(engine, replies)
    write = run.tool_calls[-1]
    assert write.tool == "send_correction_request"
    assert write.arguments["invoice_id"] == lay.case.invoice.invoice_id
    assert write.status == "executed"


def test_revise_sends_feedback_to_the_resolver_before_anything_is_written(
    engine: PolicyEngine,
) -> None:
    first = propose("route_to_buyer", reason_code="price_change_review")
    replies = [
        TRIAGE,
        INVESTIGATE,
        REPORT,
        first,
        verdict("revise", "price is over the limit: ask for a correction"),
        CORRECTION,
        verdict("accept"),
    ]
    run, provider, _ = go(engine, replies)
    assert run.revisions == 1
    assert run.calls_by_role["resolver"] == 2
    second_briefing = [r for r in provider.requests if r.metadata["role"] == "resolver"][1]
    text = second_briefing.messages[0].content
    assert "SUPERVISOR FEEDBACK: price is over the limit" in text
    assert "YOUR PREVIOUS PROPOSAL:" in text
    writes = [c for c in run.tool_calls if c.tool != "retrieve_policy"]
    assert [c.tool for c in writes] == ["send_correction_request"]  # the first proposal never ran
    assert run.decision is not None
    assert run.decision.action == "request_correction"


def test_a_second_revise_becomes_a_safe_escalation(engine: PolicyEngine) -> None:
    replies = [
        TRIAGE,
        INVESTIGATE,
        REPORT,
        CORRECTION,
        verdict("revise", "fix a"),
        CORRECTION,
        verdict("revise", "fix b"),
    ]
    run, _, _ = go(engine, replies)
    assert run.status == "finished"
    assert not run.forced
    assert run.decision is not None
    assert run.decision.action == "escalate"
    assert run.decision.requires_human_approval
    assert "fix b" in run.decision.rationale
    assert [c.tool for c in run.tool_calls] == ["retrieve_policy"]  # no write at all


def test_supervisor_escalate_overrides_the_proposal(engine: PolicyEngine) -> None:
    replies = [TRIAGE, INVESTIGATE, REPORT, CORRECTION, verdict("escalate", "evidence conflicts")]
    run, _, _ = go(engine, replies)
    assert run.decision is not None
    assert run.decision.action == "escalate"
    assert [c.tool for c in run.tool_calls] == ["retrieve_policy"]


def test_without_the_supervisor_the_proposal_is_executed_directly(engine: PolicyEngine) -> None:
    config = MultiConfig(provider="fake", model="m", use_supervisor=False)
    run, provider, _ = go(engine, [TRIAGE, INVESTIGATE, REPORT, CORRECTION], config)
    assert "supervisor" not in roles(provider)
    assert run.status == "finished"
    assert run.tool_calls[-1].tool == "send_correction_request"
    assert "supervisor" not in run.calls_by_role


def test_a_failed_role_stops_the_case_as_a_forced_escalation(engine: PolicyEngine) -> None:
    run, provider, _ = go(engine, [TRIAGE, "garbage", "garbage again"])
    assert run.status == "protocol_error"
    assert run.forced
    assert run.decision is None
    assert run.effective_action == "escalate"
    assert roles(provider) == ["triage", "investigator", "investigator"]
    assert all(c.tool == "retrieve_policy" for c in run.tool_calls)  # no write happened


def test_the_gate_still_decides_what_takes_effect(engine: PolicyEngine) -> None:
    approve = propose("approve_within_tolerance")  # price is over tolerance for this case
    run, _, lay = go(engine, [TRIAGE, INVESTIGATE, REPORT, approve, verdict("accept")])
    write = run.tool_calls[-1]
    assert write.tool == "approve_invoice"
    assert write.status == "denied"
    assert [e.tool for e in lay.audit.events if e.tool == "approve_invoice"] == ["approve_invoice"]
    assert not any(r.status == "executed" for r in run.tool_calls)


@pytest.mark.integration
def test_an_interrupted_case_resumes_from_its_last_finished_node(
    engine: PolicyEngine, tmp_path: Path
) -> None:
    with sqlite_checkpointer(tmp_path / "graph.sqlite") as saver:
        first = ScriptedProvider(
            [TRIAGE, INVESTIGATE, REPORT, CORRECTION, BudgetExceeded("daily budget used up")]
        )
        lay = layer(engine)
        with pytest.raises(BudgetExceeded):
            run_multi_agent(lay.case, lay, first, CONFIG, checkpointer=saver)
        assert roles(first) == [
            "triage",
            "investigator",
            "investigator",
            "resolver",
            "supervisor",
        ]
        # A new process: new provider, new tool layer, same checkpoint. Only the supervisor runs.
        second = ScriptedProvider([verdict("accept")])
        lay2 = layer(engine)
        run = run_multi_agent(lay2.case, lay2, second, CONFIG, checkpointer=saver)
    assert roles(second) == ["supervisor"]
    assert run.status == "finished"
    assert run.llm_calls == 5  # four finished before the stop, the failed call is not counted
    assert [c.tool for c in run.tool_calls] == ["retrieve_policy", "send_correction_request"]
    assert run.tool_calls[-1].status == "executed"


@pytest.mark.integration
def test_a_finished_case_is_returned_from_the_checkpoint_without_new_calls(
    engine: PolicyEngine, tmp_path: Path
) -> None:
    with sqlite_checkpointer(tmp_path / "graph.sqlite") as saver:
        lay = layer(engine)
        run = run_multi_agent(lay.case, lay, ScriptedProvider(HAPPY), CONFIG, checkpointer=saver)
        again = run_multi_agent(lay.case, lay, ScriptedProvider([]), CONFIG, checkpointer=saver)
    assert again == run


@pytest.mark.integration
def test_spans_cover_the_case_nodes_llm_calls_and_tools_without_payloads(
    engine: PolicyEngine, tmp_path: Path
) -> None:
    path = tmp_path / "traces.jsonl"
    tracing = file_tracing(path)
    lay = layer(engine)
    run_multi_agent(lay.case, lay, ScriptedProvider(HAPPY), CONFIG, tracing=tracing)
    tracing.close()
    text = path.read_text(encoding="utf-8")
    spans = [json.loads(line) for line in text.splitlines()]
    names = [s["name"] for s in spans]
    assert names.count("case") == 1
    assert {"node.triage", "node.investigator", "node.resolver", "node.supervisor"} <= set(names)
    assert "node.executor" in names
    assert names.count("llm") == 5
    assert names.count("tool") == 2
    case_span = next(s for s in spans if s["name"] == "case")
    assert case_span["attributes"]["status"] == "finished"
    assert len({s["trace_id"] for s in spans}) == 1
    assert "CASE:" not in text and "SYSTEM" not in text  # ids, counts and statuses only


@pytest.mark.integration
def test_a_network_failure_mid_case_stops_the_run_and_resumes_without_repeating_work(
    engine: PolicyEngine, tmp_path: Path
) -> None:
    with sqlite_checkpointer(tmp_path / "graph.sqlite") as saver:
        down = ScriptedProvider([TRIAGE, TransientLLMError("transport error: ConnectError")])
        lay = layer(engine)
        with pytest.raises(ProviderUnavailable):
            run_multi_agent(lay.case, lay, down, CONFIG, checkpointer=saver)
        assert roles(down) == ["triage", "investigator"]
        back = ScriptedProvider([INVESTIGATE, REPORT, CORRECTION, verdict("accept")])
        lay2 = layer(engine)
        run = run_multi_agent(lay2.case, lay2, back, CONFIG, checkpointer=saver)
    assert roles(back) == ["investigator", "investigator", "resolver", "supervisor"]
    assert run.status == "finished"
    assert not run.forced
    assert run.calls_by_role["triage"] == 1  # triage was not asked again

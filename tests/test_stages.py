from __future__ import annotations

import json
from pathlib import Path

import pytest

from invoice_agent.agent import AgentDecision, AgentRun
from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.llm import Message
from invoice_agent.runner import RunSpec, execute
from invoice_agent.stages import build_stage_report, stage_outputs


def say(role: str, body: dict[str, object]) -> Message:
    return Message(role="assistant", content=f"[{role}] {json.dumps(body)}")


def test_the_last_valid_reply_of_each_role_is_read_back() -> None:
    run = AgentRun(
        case_id="C-0063",
        status="finished",
        transcript=(
            Message(role="user", content="[triage] CASE: {}"),
            say("triage", {"type": "triage", "suspected_types": ["quantity_mismatch"]}),
            say("investigator", {"type": "call_tool", "tool": "x", "arguments": {}}),
            Message(role="assistant", content="[investigator] not json"),
            say("investigator", {"type": "report", "primary_type": "price_mismatch"}),
            say("resolver", {"type": "propose", "action": "request_correction"}),
            say("resolver", {"type": "propose", "action": "approve_within_tolerance"}),
            say("supervisor", {"type": "verdict", "verdict": "accept"}),
        ),
    )
    out = stage_outputs(run)
    assert out["triage"]["suspected_types"] == ["quantity_mismatch"]
    assert out["investigator"]["primary_type"] == "price_mismatch"  # tool calls are skipped
    assert out["resolver"]["action"] == "approve_within_tolerance"  # the last proposal wins
    assert out["supervisor"]["verdict"] == "accept"


def test_the_report_separates_a_misled_investigator_from_a_wrong_resolver() -> None:
    dataset = load_dataset()
    labels = {lb.case_id: lb for lb in dataset.labels}
    label = labels["C-0063"]  # price_mismatch, approve
    other = "quantity_mismatch"
    decision = AgentDecision(
        primary_type=other,  # type: ignore[arg-type]
        urgency=label.urgency,
        action="request_correction",
        requires_human_approval=False,
    )
    misled = AgentRun(
        case_id="C-0063",
        status="finished",
        decision=decision,
        transcript=(
            say("triage", {"type": "triage", "suspected_types": [other]}),
            say("investigator", {"type": "report", "primary_type": other}),
            say("resolver", {"type": "propose", "action": "request_correction"}),
        ),
    )
    text = build_stage_report("misled", [misled], labels)
    assert "| Triage named the true type among its suspects | 0 of 1 |" in text
    assert "| Investigator right, when triage missed the true type | 0 of 1 |" in text
    assert "| Resolver right, when the investigator reported another type | 0 of 1 |" in text
    assert "C-0063 | price_mismatch | quantity_mismatch | quantity_mismatch" in text
    assert "(WRONG)" in text


@pytest.mark.integration
def test_a_perfect_run_scores_every_stage(tmp_path: Path) -> None:
    execute(
        RunSpec(
            run_id="perfect",
            provider="fake-oracle",
            model="",
            split="dev_subset",
            system="multi",
            limit=8,
            runs_root=tmp_path,
            usage_log=tmp_path / "u.jsonl",
        )
    )
    dataset = load_dataset()
    runs = RunStore(tmp_path / "_local", "perfect").load_all()
    text = build_stage_report("perfect", runs, {lb.case_id: lb for lb in dataset.labels})
    assert "| Triage named the true type among its suspects | 8 of 8 |" in text
    assert "| Investigator reported the true type, overall | 8 of 8 |" in text
    assert "| Resolver chose the right action, overall | 8 of 8 |" in text
    assert "Supervisor verdicts: accept 8." in text

"""Phase 3b (ADR-029): the figures-only match tool, clause ordering, and fields set in code."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from invoice_agent.agent import (
    PROMPT_VERSION,
    SYSTEM_PROMPT,
    AgentConfig,
    AgentDecision,
    AgentRun,
    run_agent,
)
from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import grade
from invoice_agent.fakes import ScriptedProvider
from invoice_agent.graph import run_multi_agent
from invoice_agent.models import Dataset
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.roles import MultiConfig
from invoice_agent.rules import EngineRules
from invoice_agent.runner import RunSpec, execute
from invoice_agent.tools import MockToolLayer
from tests import factories as f


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


def layer_for(dataset: Dataset, engine: PolicyEngine, case_id: str) -> MockToolLayer:
    case = next(c for c in dataset.cases if c.case_id == case_id)
    return MockToolLayer(dataset.world, engine, case)


# ----------------------------------------------------------------------------- match tool


def test_match_tool_gives_the_figures_the_agent_had_to_work_out(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    # C-0063: 38.70 invoiced against 38.53 on the PO, over 126 units.
    result = layer_for(dataset, engine, "C-0063").call("match_invoice_to_po", {})
    assert result.ok and result.data["found"]
    line = result.data["lines"][0]
    assert line["unit_price_difference"] == "0.17"
    assert line["unit_price_difference_pct_of_po_price"] == "0.44"
    assert line["price_difference_value"] == "21.42"
    assert result.data["totals"]["price_difference_value"] == "21.42"


def test_match_tool_agrees_with_the_policy_engine_on_every_case(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    checked = 0
    for case in dataset.cases:
        ctx = engine.context(case, dataset.world)
        data = MockToolLayer(dataset.world, engine, case).call("match_invoice_to_po", {}).data
        if not data["found"]:
            assert ctx.po is None
            continue
        diffs = {d.line_no: d for d in ctx.price_diffs}
        quantities = {q.line_no: q for q in ctx.line_qtys}
        for line in data["lines"]:
            d, q = diffs[line["line_no"]], quantities[line["line_no"]]
            assert Decimal(line["price_difference_value"]) == d.value_diff
            if line["unit_price_difference_pct_of_po_price"] is not None:
                assert Decimal(line["unit_price_difference_pct_of_po_price"]) == round(d.pct, 2)
            assert line["received_qty"] == q.received
            assert line["qty_over_received"] == max(q.invoiced - q.received, 0)
        checked += 1
    assert checked > 100


def test_match_tool_reports_figures_never_verdicts(dataset: Dataset, engine: PolicyEngine) -> None:
    def booleans(value: Any) -> list[str]:
        if isinstance(value, bool):
            return [str(value)]
        if isinstance(value, dict):
            return [b for v in value.values() for b in booleans(v)]
        if isinstance(value, list):
            return [b for v in value for b in booleans(v)]
        return []

    for case in dataset.cases[:60]:
        data = MockToolLayer(dataset.world, engine, case).call("match_invoice_to_po", {}).data
        assert booleans({k: v for k, v in data.items() if k != "found"}) == []
        text = json.dumps(data).lower()
        for word in ("tolerance", "within", "exceeds", "approve", "action"):
            assert word not in text


def test_match_tool_handles_missing_and_unknown_pos(dataset: Dataset, engine: PolicyEngine) -> None:
    no_ref = next(c for c in dataset.cases if c.invoice.po_reference is None)
    lay = MockToolLayer(dataset.world, engine, no_ref)
    assert lay.call("match_invoice_to_po", {}).data["found"] is False
    assert "pass po_id" in lay.call("match_invoice_to_po", {}).data["reason"]
    assert lay.call("match_invoice_to_po", {"po_id": "PO-NOPE"}).data == {
        "found": False,
        "po_id": "PO-NOPE",
    }
    some_po = next(iter(dataset.world.purchase_orders))
    assert lay.call("match_invoice_to_po", {"po_id": some_po}).data["found"] is True


def test_match_tool_is_read_only_and_audited(dataset: Dataset, engine: PolicyEngine) -> None:
    lay = layer_for(dataset, engine, "C-0063")
    lay.call("match_invoice_to_po", {})
    assert lay.outbox.records == []
    assert [e.tool for e in lay.audit.events] == ["match_invoice_to_po"]


# ----------------------------------------------------------------------------- clause order


def test_catch_all_clauses_are_flagged_and_listed_last(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    lay = layer_for(dataset, engine, "C-0063")
    hits = lay.call("retrieve_policy", {"query": "price mismatch tolerance", "k": 3}).data[
        "clauses"
    ]
    ids = [h["clause_id"] for h in hits]
    assert "PM-6" in ids
    assert ids[-1] == "PM-6" and hits[-1]["fallback"] is True
    assert all("fallback" not in h for h in hits[:-1])


def test_only_rules_without_conditions_are_fallbacks(engine: PolicyEngine) -> None:
    from invoice_agent.tools import PolicyIndex

    index = PolicyIndex(engine.policy)
    expected = {
        rule["id"]
        for rules in engine.policy["rules"].values()
        for rule in rules
        if not rule["when"]
    }
    flagged = {cid for cid, payload in index._payloads.items() if payload.get("fallback")}
    assert flagged == expected
    assert expected  # the policy does have catch-all clauses
    assert not any(cid.startswith("G-") for cid in flagged)


# ----------------------------------------------------------------------------- fields in code


def test_derived_urgency_and_flag_match_every_label_given_the_right_action(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    labels = {lb.case_id: lb for lb in dataset.labels}
    for case in dataset.cases:
        label = labels[case.case_id]
        assert engine.urgency(case) == label.urgency
        flag = engine.requires_human_approval(label.expected_action, case, dataset.world)
        assert flag == label.requires_human_approval, case.case_id


def test_the_flag_follows_the_action_that_was_chosen(
    dataset: Dataset, engine: PolicyEngine
) -> None:
    case = next(c for c in dataset.cases if c.case_id == "C-0064")
    rules = EngineRules(engine, dataset.world)
    assert rules.requires_human_approval("raise_dispute", case) is True
    assert rules.requires_human_approval("escalate", case) is True


def finish(urgency: str, human: bool, action: str = "request_correction") -> str:
    return json.dumps(
        {
            "type": "finish",
            "primary_type": "price_mismatch",
            "urgency": urgency,
            "action": action,
            "requires_human_approval": human,
            "rationale": "r",
        }
    )


def test_single_agent_keeps_the_models_values_next_to_the_computed_ones(
    engine: PolicyEngine,
) -> None:
    sc = f.rule_scenarios()["PM-6"]
    lay = MockToolLayer(sc.world, engine, sc.case)
    wrong_urgency = "critical" if engine.urgency(sc.case) != "critical" else "low"
    provider = ScriptedProvider([finish(wrong_urgency, True, "escalate")])
    rules = EngineRules(engine, sc.world)
    run = run_agent(sc.case, lay, provider, AgentConfig(provider="f", model="m"), rules=rules)
    assert run.decision is not None and run.model_decision is not None
    assert run.model_decision.urgency == wrong_urgency
    assert run.decision.urgency == engine.urgency(sc.case)
    assert run.decision.action == run.model_decision.action == "escalate"
    assert run.decision.requires_human_approval is True  # escalation always needs a person


def test_without_rules_the_model_values_stand_and_nothing_is_duplicated(
    engine: PolicyEngine,
) -> None:
    sc = f.rule_scenarios()["PM-6"]
    lay = MockToolLayer(sc.world, engine, sc.case)
    provider = ScriptedProvider([finish("low", False)])
    run = run_agent(sc.case, lay, provider, AgentConfig(provider="f", model="m"))
    assert run.model_decision is None
    assert run.decision is not None and run.decision.urgency == "low"


def test_multi_agent_applies_the_same_rules(engine: PolicyEngine) -> None:
    sc = f.rule_scenarios()["PM-6"]
    lay = MockToolLayer(sc.world, engine, sc.case)
    wrong = "critical" if engine.urgency(sc.case) != "critical" else "low"
    replies = [
        json.dumps(
            {"type": "triage", "suspected_types": ["price_mismatch"], "urgency": wrong, "notes": ""}
        ),
        json.dumps(
            {
                "type": "report",
                "primary_type": "price_mismatch",
                "issues": [],
                "evidence_gap": False,
                "summary": "s",
            }
        ),
        json.dumps(
            {
                "type": "propose",
                "action": "raise_dispute",
                "write_arguments": {"reason_code": "price_over_limit"},
                "requires_human_approval": False,
                "rationale": "r",
            }
        ),
        json.dumps({"type": "verdict", "verdict": "accept", "feedback": ""}),
    ]
    run = run_multi_agent(
        sc.case,
        lay,
        ScriptedProvider(replies),
        MultiConfig(provider="f", model="m"),
        rules=EngineRules(engine, sc.world),
        sleep=lambda _: None,
    )
    assert run.decision is not None and run.model_decision is not None
    assert run.model_decision.urgency == wrong
    assert run.model_decision.requires_human_approval is False
    assert run.decision.urgency == engine.urgency(sc.case)
    assert run.decision.requires_human_approval is True  # a dispute always needs a person


def test_grading_scores_the_final_and_the_models_own_fields_separately(dataset: Dataset) -> None:
    label = next(lb for lb in dataset.labels if lb.case_id == "C-0064")
    wrong_urgency = "critical" if label.urgency != "critical" else "low"
    right = AgentDecision(
        primary_type=label.primary_type,
        urgency=label.urgency,
        action=label.expected_action,
        requires_human_approval=label.requires_human_approval,
    )
    raw = right.model_copy(
        update={
            "urgency": wrong_urgency,
            "requires_human_approval": not label.requires_human_approval,
        }
    )
    run = AgentRun(case_id="C-0064", status="finished", decision=right, model_decision=raw)
    g = grade(run, label, bank_mismatch=False)
    assert g.urgency_correct and g.human_correct
    assert not g.urgency_model_correct and not g.human_model_correct
    # a run that never replaced anything reports the same values both ways
    plain = grade(
        AgentRun(case_id="C-0064", status="finished", decision=raw), label, bank_mismatch=False
    )
    assert plain.urgency_correct == plain.urgency_model_correct is False


def test_a_po_match_counts_as_the_required_po_lookup_only_in_the_evidence_metric(
    dataset: Dataset,
) -> None:
    from invoice_agent.agent import ToolCallRecord

    label = next(lb for lb in dataset.labels if lb.case_id == "C-0063")
    assert "lookup_purchase_order" in label.required_tools

    def call(tool: str) -> ToolCallRecord:
        return ToolCallRecord(tool=tool, arguments={}, ok=True, status="ok")

    decision = AgentDecision(
        primary_type=label.primary_type,
        urgency=label.urgency,
        action=label.expected_action,
        requires_human_approval=label.requires_human_approval,
    )
    used_match = AgentRun(
        case_id="C-0063",
        status="finished",
        decision=decision,
        tool_calls=(call("match_invoice_to_po"), call("retrieve_policy")),
    )
    g = grade(used_match, label, bank_mismatch=False)
    assert not g.tools_correct  # the strict metric keeps its v1 meaning
    assert g.evidence_correct
    only_policy = AgentRun(
        case_id="C-0063",
        status="finished",
        decision=decision,
        tool_calls=(call("retrieve_policy"),),
    )
    assert not grade(only_policy, label, bank_mismatch=False).evidence_correct


# ----------------------------------------------------------------------------- prompts, runner


def test_prompts_name_the_new_tool_and_the_fallback_rule() -> None:
    assert PROMPT_VERSION == "single-v2"
    assert "match_invoice_to_po" in SYSTEM_PROMPT
    assert "marked fallback" in SYSTEM_PROMPT
    for number in ("2%", "50 GBP", "2,500"):
        assert number not in SYSTEM_PROMPT


@pytest.mark.integration
def test_runner_records_whether_fields_were_computed(tmp_path: Path) -> None:
    def run(run_id: str, derive: bool) -> dict[str, Any]:
        return execute(
            RunSpec(
                run_id=run_id,
                provider="fake-oracle",
                model="",
                split="dev_subset",
                limit=4,
                derive_fields=derive,
                runs_root=tmp_path,
                usage_log=tmp_path / "usage.jsonl",
            )
        )

    assert run("on", True)["meta"]["derive_fields"] is True
    assert run("off", False)["meta"]["derive_fields"] is False

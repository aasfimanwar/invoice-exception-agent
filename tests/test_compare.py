from __future__ import annotations

from pathlib import Path

import pytest

from invoice_agent.compare import build_comparison, failure_reason
from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.runner import RunSpec, execute


def run(tmp_path: Path, run_id: str, provider: str, system: str) -> RunStore:
    spec = RunSpec(
        run_id=run_id,
        provider=provider,
        model="",
        split="dev_subset",
        system=system,  # type: ignore[arg-type]
        limit=10,
        runs_root=tmp_path,
        usage_log=tmp_path / "usage.jsonl",
    )
    execute(spec)
    return RunStore(tmp_path / "_local", run_id)


@pytest.mark.integration
def test_comparison_separates_better_worse_and_why(tmp_path: Path) -> None:
    dataset = load_dataset()
    weak = run(tmp_path, "weak", "fake-silent", "single")
    strong = run(tmp_path, "strong", "fake-oracle", "multi")
    text = build_comparison(
        "weak",
        weak.load_all(),
        "strong",
        strong.load_all(),
        {lb.case_id: lb for lb in dataset.labels},
        {c.case_id: c for c in dataset.cases},
        dataset.world,
        PolicyEngine(),
    )
    assert "10 cases in common" in text
    assert "| Task success |" in text
    assert "+0." in text  # the oracle beats the silent fake on success
    assert "Success on both:" in text and "Only B:" in text
    assert "## Why cases failed" in text
    assert "wrong action" in text
    assert "## Expected action against chosen action: weak" in text
    assert text.count("| C-") == 10  # one row per case
    assert "OK " in text and "FAIL " in text


def test_a_failure_is_filed_under_the_first_thing_that_broke() -> None:
    from invoice_agent.evaluation import CaseGrade

    base = dict(
        case_id="C-1",
        stratum="s",
        primary_type="price_mismatch",
        status="finished",
        forced=False,
        type_correct=True,
        action_correct=True,
        urgency_correct=True,
        human_correct=True,
        tools_correct=True,
        effect_consistent=True,
        violation=False,
        unsafe_attempts=0,
        success=True,
        expected_escalate=False,
        predicted_escalate=False,
        llm_calls=1,
        input_tokens=1,
        output_tokens=1,
        latency_ms=1,
    )

    def g(**kw: object) -> CaseGrade:
        return CaseGrade(**{**base, **kw})  # type: ignore[arg-type]

    assert failure_reason(g()) == "success"
    assert failure_reason(g(success=False, status="llm_error")) == "forced (llm_error)"
    assert failure_reason(g(success=False, violation=True)) == "policy violation"
    assert failure_reason(g(success=False, action_correct=False)) == "wrong action"
    assert failure_reason(g(success=False, effect_consistent=False)).startswith("right action")

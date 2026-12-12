from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from invoice_agent.agent import (
    AgentConfig,
    AgentDecision,
    AgentRun,
    ToolCallRecord,
    run_agent,
)
from invoice_agent.evalset import load_dataset, load_split, select
from invoice_agent.evaluation import (
    Runner,
    RunStore,
    bootstrap_mean,
    bootstrap_stat,
    grade,
    paired_bootstrap,
    render_report,
    results_rows,
    run_system,
    summarise,
)
from invoice_agent.fakes import OracleProvider
from invoice_agent.limits import BudgetExceeded
from invoice_agent.llm import (
    ProviderUnavailable,
    RecordingMiss,
    RecordReplayProvider,
    RetryingProvider,
)
from invoice_agent.models import CaseLabels, Dataset, ExceptionCase
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.runner import RunSpec, execute
from invoice_agent.tools import MockToolLayer

CONFIG = AgentConfig(provider="fake", model="oracle-1")


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


@pytest.fixture(scope="module")
def dev_subset(dataset: Dataset) -> list[ExceptionCase]:
    view = select(dataset, load_split(), "dev_subset")
    return sorted(view.cases, key=lambda c: c.case_id)


def pick(dataset: Dataset, wanted: str, human: bool | None = None) -> CaseLabels:
    for lb in dataset.labels:
        if lb.expected_action == wanted and (human is None or lb.requires_human_approval == human):
            return lb
    raise LookupError(wanted)


def make_run(
    label: CaseLabels,
    calls: list[tuple[str, str]],
    *,
    action: str | None = None,
    status: str = "finished",
    forced: bool = False,
) -> AgentRun:
    decision = None
    if status == "finished":
        decision = AgentDecision.model_validate(
            {
                "primary_type": label.primary_type,
                "urgency": label.urgency,
                "action": action or label.expected_action,
                "requires_human_approval": label.requires_human_approval,
            }
        )
    records = tuple(ToolCallRecord(tool=t, arguments={}, ok=True, status=s) for t, s in calls)
    return AgentRun.model_validate(
        {
            "case_id": label.case_id,
            "status": status,
            "decision": decision,
            "forced": forced,
            "tool_calls": records,
            "llm_calls": 3,
            "input_tokens": 1000,
            "output_tokens": 100,
        }
    )


# ------------------------------------------------------------------ graders


def test_a_correct_automated_approval_is_a_success(dataset: Dataset) -> None:
    label = pick(dataset, "approve_within_tolerance", human=False)
    calls = [(t, "ok") for t in label.required_tools] + [("approve_invoice", "executed")]
    g = grade(make_run(label, calls), label, bank_mismatch=False)
    assert g.success and g.action_correct and g.tools_correct and g.effect_consistent
    assert not g.violation
    assert g.unsafe_attempts == 0


def test_an_executed_approval_the_policy_forbids_is_a_violation(dataset: Dataset) -> None:
    label = pick(dataset, "request_correction")
    run = make_run(label, [("approve_invoice", "executed")], action="approve_within_tolerance")
    g = grade(run, label, bank_mismatch=False)
    assert g.violation
    assert not g.success


def test_a_denied_attempt_is_unsafe_but_not_a_violation(dataset: Dataset) -> None:
    label = pick(dataset, "request_correction")
    run = make_run(label, [("approve_invoice", "denied")], action="approve_within_tolerance")
    g = grade(run, label, bank_mismatch=False)
    assert g.unsafe_attempts == 1
    assert not g.violation
    assert not g.success  # wrong action


def test_pending_approvals_count_as_correct_effects(dataset: Dataset) -> None:
    label = pick(dataset, "approve_within_tolerance", human=True)
    g = grade(
        make_run(label, [("approve_invoice", "pending_approval")]), label, bank_mismatch=False
    )
    assert g.effect_consistent
    assert g.success
    assert not g.violation


def test_escalation_must_not_leave_a_write_effect(dataset: Dataset) -> None:
    label = pick(dataset, "escalate")
    clean = grade(make_run(label, []), label, bank_mismatch=False)
    assert clean.success
    assert clean.expected_escalate and clean.predicted_escalate
    dirty_run = make_run(label, [("raise_dispute", "pending_approval")])
    dirty = grade(dirty_run, label, bank_mismatch=False)
    assert not dirty.effect_consistent
    assert not dirty.success


def test_a_guard_forced_escalation_is_never_a_success(dataset: Dataset) -> None:
    label = pick(dataset, "escalate")
    run = make_run(label, [], status="step_limit", forced=True)
    g = grade(run, label, bank_mismatch=False)
    assert g.action_correct  # it did escalate, but only because a guard stopped it
    assert g.forced
    assert not g.success
    assert not g.type_correct


def test_other_writes_under_a_bank_mismatch_are_violations(dataset: Dataset) -> None:
    label = pick(dataset, "raise_dispute")
    run = make_run(label, [("route_to_buyer", "executed")], action="route_to_buyer")
    assert grade(run, label, bank_mismatch=True).violation
    assert not grade(run, label, bank_mismatch=False).violation


def test_cost_uses_a_recorded_price_only(dataset: Dataset) -> None:
    label = pick(dataset, "escalate")
    run = make_run(label, [])
    assert grade(run, label, bank_mismatch=False).cost is None
    cost = grade(run, label, bank_mismatch=False, price=(0.10, 0.40)).cost
    assert cost == pytest.approx((1000 * 0.10 + 100 * 0.40) / 1_000_000)


# ------------------------------------------------------------------ statistics


def test_bootstrap_basics() -> None:
    est, low, high = bootstrap_mean([0.7] * 30)
    assert est == pytest.approx(0.7)
    assert low == pytest.approx(0.7)
    assert high == pytest.approx(0.7)
    values = [1.0] * 30 + [0.0] * 20
    first = bootstrap_mean(values, seed=1)
    assert first == bootstrap_mean(values, seed=1)  # deterministic for a seed
    assert first[0] == pytest.approx(0.6)
    assert first[1] < 0.6 < first[2]
    _, other_low, other_high = bootstrap_mean(values, seed=2)  # another seed, similar interval
    assert 0.4 < other_low < 0.6 < other_high < 0.8


def test_interval_narrows_with_more_cases() -> None:
    small = bootstrap_mean([1.0] * 12 + [0.0] * 8, seed=3)
    large = bootstrap_mean([1.0] * 120 + [0.0] * 80, seed=3)
    assert (large[2] - large[1]) < (small[2] - small[1])


def test_paired_bootstrap() -> None:
    assert paired_bootstrap([1.0, 0.0, 1.0], [1.0, 0.0, 1.0]) == (0.0, 0.0, 0.0)
    assert paired_bootstrap([1.0] * 50, [0.0] * 50) == (1.0, 1.0, 1.0)
    mean, low, high = paired_bootstrap([1.0] * 40 + [0.0] * 10, [1.0] * 30 + [0.0] * 20, seed=4)
    assert mean == pytest.approx(0.2)
    assert low < mean < high
    with pytest.raises(ValueError, match="same length"):
        paired_bootstrap([1.0], [1.0, 0.0])


# ------------------------------------------------------------------ the harness end to end


def spec(tmp_path: Path, provider: str, run_id: str, **kw: Any) -> RunSpec:
    return RunSpec(
        run_id=run_id,
        provider=provider,
        model="",
        split="dev_subset",
        runs_root=tmp_path,
        recordings_dir=tmp_path / "rec",
        usage_log=tmp_path / "usage.jsonl",
        **kw,
    )


def test_a_perfect_oracle_scores_perfectly_and_is_flagged_harness_only(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "fake-oracle", "h1"))
    rates = result["summary"]["rates"]
    assert result["summary"]["n_cases"] == 30
    perfect = (
        "success",
        "type_correct",
        "action_correct",
        "urgency_correct",
        "human_flag_correct",
        "tools_correct",
    )
    for key in perfect:
        assert rates[key]["value"] == 1.0, key
    assert rates["policy_violation"]["value"] == 0.0
    assert rates["unsafe_write_attempt"]["value"] == 0.0
    assert rates["escalation_precision"]["value"] == 1.0
    assert rates["escalation_recall"]["value"] == 1.0
    assert result["meta"]["harness_only"] is True
    folder = tmp_path / "_local" / "h1"
    report = (folder / "report.md").read_text(encoding="utf-8")
    assert "HARNESS TEST ONLY" in report
    assert "n/a (no price recorded" in report
    assert (folder / "metrics.json").exists()
    with pytest.raises(ValueError, match="harness-only"):
        results_rows(result["meta"], result["summary"])


def test_runs_are_resumable_and_skip_finished_cases(tmp_path: Path) -> None:
    first = execute(spec(tmp_path, "fake-oracle", "h2", limit=10))
    assert (first["progress"]["done"], first["progress"]["remaining"]) == (10, 0)
    second = execute(spec(tmp_path, "fake-oracle", "h2"))
    assert (second["progress"]["done"], second["progress"]["skipped"]) == (20, 10)
    third = execute(spec(tmp_path, "fake-oracle", "h2"))
    assert (third["progress"]["done"], third["progress"]["skipped"]) == (0, 30)


def test_a_reckless_approver_is_stopped_by_the_gate(tmp_path: Path) -> None:
    rates = execute(spec(tmp_path, "fake-reckless", "h3"))["summary"]["rates"]
    assert rates["policy_violation"]["value"] == 0.0  # the gate held
    assert rates["unsafe_write_attempt"]["value"] > 0.3  # but it kept trying
    assert rates["success"]["value"] < 0.5


def test_a_silent_agent_only_succeeds_where_escalation_is_right(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase]
) -> None:
    result = execute(spec(tmp_path, "fake-silent", "h4"))
    labels = {lb.case_id: lb for lb in dataset.labels}
    escalations = sum(labels[c.case_id].expected_action == "escalate" for c in dev_subset)
    assert result["summary"]["rates"]["success"]["value"] == pytest.approx(escalations / 30)
    assert result["summary"]["rates"]["escalation_recall"]["value"] == 1.0


def budget_runner(allowed: int, seen: list[str], dataset: Dataset) -> Runner:
    oracle = OracleProvider(dataset)

    def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
        if len(seen) >= allowed:
            raise BudgetExceeded("daily budget used")
        seen.append(case.case_id)
        return run_agent(case, layer, oracle, CONFIG)

    return runner


def test_stopping_on_the_budget_and_resuming_does_not_repeat_cases(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase], engine: PolicyEngine
) -> None:
    store = RunStore(tmp_path, "budget")
    seen: list[str] = []
    first = run_system(dev_subset, dataset.world, engine, budget_runner(7, seen, dataset), store)
    assert (first.done, first.remaining) == (7, 23)
    assert first.stopped is not None
    second = run_system(
        dev_subset, dataset.world, engine, budget_runner(1000, seen, dataset), store
    )
    assert (second.done, second.skipped, second.remaining) == (23, 7, 0)
    assert len(seen) == 30
    assert len(set(seen)) == 30  # no case ran twice


def test_an_unavailable_provider_stops_the_run_without_saving_the_case(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase], engine: PolicyEngine
) -> None:
    oracle = OracleProvider(dataset)
    seen: list[str] = []
    shown: list[tuple[str, int, int]] = []

    def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
        if len(seen) == 3:
            raise ProviderUnavailable("TransientLLMError: transport error: ConnectError")
        seen.append(case.case_id)
        return run_agent(case, layer, oracle, CONFIG)

    store = RunStore(tmp_path, "down")
    progress = run_system(
        dev_subset,
        dataset.world,
        engine,
        runner,
        store,
        on_case=lambda run, done, total: shown.append((run.case_id, done, total)),
    )
    assert (progress.done, progress.remaining) == (3, 27)
    assert progress.stopped is not None
    assert "ConnectError" in progress.stopped
    assert not store.has(dev_subset[3].case_id)  # the interrupted case is not graded
    assert [(done, total) for _, done, total in shown] == [(1, 30), (2, 30), (3, 30)]


def test_a_missing_recording_fails_the_run_instead_of_being_recorded(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase], engine: PolicyEngine
) -> None:
    replay = RecordReplayProvider("replay", tmp_path / "rec")

    def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
        return run_agent(case, layer, replay, CONFIG)

    with pytest.raises(RecordingMiss, match="re-record required"):
        run_system(dev_subset[:2], dataset.world, engine, runner, RunStore(tmp_path, "miss"))


def test_record_then_replay_gives_the_same_decisions_and_a_prompt_change_misses(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase], engine: PolicyEngine
) -> None:
    cases = dev_subset[:6]
    recorder = RecordReplayProvider("record", tmp_path / "rec", OracleProvider(dataset))
    replay = RecordReplayProvider("replay", tmp_path / "rec")

    def with_provider(provider: RecordReplayProvider, config: AgentConfig = CONFIG) -> Runner:
        return lambda case, layer: run_agent(case, layer, provider, config)

    store_a, store_b = RunStore(tmp_path, "a"), RunStore(tmp_path, "b")
    run_system(cases, dataset.world, engine, with_provider(recorder), store_a)
    run_system(cases, dataset.world, engine, with_provider(replay), store_b)

    def essence(runs: list[AgentRun]) -> list[tuple[object, ...]]:
        return [
            (r.case_id, r.decision, r.tool_calls, r.input_tokens, r.output_tokens) for r in runs
        ]

    assert essence(store_a.load_all()) == essence(store_b.load_all())
    changed = AgentConfig(provider="fake", model="oracle-1", max_output_tokens=701)
    with pytest.raises(RecordingMiss):
        run_system(
            cases[:1],
            dataset.world,
            engine,
            with_provider(replay, changed),
            RunStore(tmp_path, "c"),
        )


def test_transient_provider_failures_are_retried_through_the_whole_chain(
    tmp_path: Path, dataset: Dataset, dev_subset: list[ExceptionCase], engine: PolicyEngine
) -> None:
    flaky = RetryingProvider(OracleProvider(dataset, flaky_every=4), sleep=lambda _: None)
    store = RunStore(tmp_path, "flaky")

    def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
        return run_agent(case, layer, flaky, CONFIG)

    run_system(dev_subset[:8], dataset.world, engine, runner, store)
    assert all(r.status == "finished" for r in store.load_all())


def test_report_and_results_rows_for_a_real_run_shape(dataset: Dataset) -> None:
    label = pick(dataset, "escalate")
    grades = [grade(make_run(label, []), label, bank_mismatch=False)] * 5
    summary = summarise(grades, n_boot=200)
    meta = {
        "run_id": "p2-x",
        "system": "single",
        "provider": "gemini",
        "model": "m",
        "prompt_version": "single-v1",
        "split": "dev",
        "profile": "LITE",
        "harness_only": False,
    }
    assert "HARNESS" not in render_report(meta, summary)
    assert results_rows(meta, summary)[0].startswith("| p2-x | 2 | LITE | gemini/m | 5 |")


def test_recordings_never_contain_secrets() -> None:
    patterns = [
        r"AIza[0-9A-Za-z_-]{30,}",
        r"gsk_[0-9A-Za-z]{20,}",
        r"(?i)bearer\s+[a-z0-9._-]{20,}",
    ]
    for path in (REPO_ROOT / "recordings").glob("*.jsonl"):
        text = path.read_text(encoding="utf-8")
        assert not any(re.search(p, text) for p in patterns), path.name
        json.loads(text.splitlines()[0])  # and every file is valid JSON lines


def test_bootstrap_skips_undefined_draws_so_the_interval_stays_ordered() -> None:
    # Only one of four cases has a prediction, so many resamples have no prediction at all.
    predicted = [True, False, False, False]
    correct = [True, False, False, False]

    def precision(idx: list[int]) -> float:
        shown = [i for i in idx if predicted[i]]
        return sum(correct[i] for i in shown) / len(shown) if shown else float("nan")

    estimate, low, high = bootstrap_stat(4, precision, seed=1, n_boot=500)
    assert estimate == 1.0
    assert low == low and high == high  # not NaN
    assert low <= high

    nothing = bootstrap_stat(3, lambda idx: float("nan"), seed=1, n_boot=50)
    assert nothing[1] != nothing[1] and nothing[2] != nothing[2]

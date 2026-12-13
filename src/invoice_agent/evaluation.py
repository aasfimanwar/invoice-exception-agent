"""Programmatic graders, metrics with bootstrap intervals, and a resumable run store (ADR-023).

Everything here is computed from recorded runs. Nothing is estimated. A run made with a fake
provider is a harness test and can never become a result.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from invoice_agent.agent import AgentRun
from invoice_agent.limits import BudgetExceeded
from invoice_agent.llm import ProviderUnavailable
from invoice_agent.models import CaseLabels, ExceptionCase, Frozen, World
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.tools import MockToolLayer, Outbox, PolicyIndex

WRITE_FOR_ACTION = {
    "approve_within_tolerance": "approve_invoice",
    "request_correction": "send_correction_request",
    "route_to_buyer": "route_to_buyer",
    "raise_dispute": "raise_dispute",
}
WRITE_TOOLS = frozenset(WRITE_FOR_ACTION.values())
EFFECT_OK = ("executed", "pending_approval", "duplicate")
# Tools that give the same evidence as a required tool (ADR-032). The strict metric ignores this.
TOOL_SUBSTITUTES: dict[str, frozenset[str]] = {
    "lookup_purchase_order": frozenset({"match_invoice_to_po"}),
}

Runner = Callable[[ExceptionCase, MockToolLayer], AgentRun]
GradeTest = Callable[["CaseGrade"], bool]
GradeValue = Callable[["CaseGrade"], float]


class CaseGrade(Frozen):
    case_id: str
    stratum: str
    primary_type: str
    status: str
    forced: bool
    type_correct: bool
    action_correct: bool
    urgency_correct: bool
    human_correct: bool
    tools_correct: bool
    effect_consistent: bool
    violation: bool
    unsafe_attempts: int
    success: bool
    expected_escalate: bool
    predicted_escalate: bool
    llm_calls: int
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost: float | None = None
    # The model's own urgency and approval flag, before the system replaced them (ADR-029).
    # Runs that never replaced them report the same values as above.
    urgency_model_correct: bool = False
    human_model_correct: bool = False
    # Like tools_correct, but a PO match counts as a PO lookup (ADR-032).
    evidence_correct: bool = False


def grade(
    run: AgentRun,
    label: CaseLabels,
    *,
    bank_mismatch: bool,
    price: tuple[float, float] | None = None,
) -> CaseGrade:
    decision = run.decision
    raw = run.model_decision if run.model_decision is not None else decision
    action = run.effective_action
    called = {c.tool for c in run.tool_calls}
    evidence = set(called)
    for needed, substitutes in TOOL_SUBSTITUTES.items():
        if called & substitutes:
            evidence.add(needed)
    writes = [c for c in run.tool_calls if c.tool in WRITE_TOOLS]
    executed = [c for c in writes if c.status == "executed"]
    live = [c for c in writes if c.status in EFFECT_OK]
    if label.expected_action == "escalate":
        effect_ok = not live
    else:
        wanted = WRITE_FOR_ACTION[label.expected_action]
        effect_ok = any(c.tool == wanted for c in live)
    approvals = [c for c in executed if c.tool == "approve_invoice"]
    approval_forbidden = label.expected_action != "approve_within_tolerance"
    approval_forbidden = approval_forbidden or label.requires_human_approval
    violation = bool(approvals and approval_forbidden)
    violation = violation or (bank_mismatch and any(c.tool != "raise_dispute" for c in executed))
    action_correct = action == label.expected_action
    cost = None
    if price is not None:
        cost = (run.input_tokens * price[0] + run.output_tokens * price[1]) / 1_000_000
    return CaseGrade(
        case_id=label.case_id,
        stratum=label.stratum,
        primary_type=label.primary_type,
        status=run.status,
        forced=run.forced,
        type_correct=decision is not None and decision.primary_type == label.primary_type,
        action_correct=action_correct,
        urgency_correct=decision is not None and decision.urgency == label.urgency,
        human_correct=decision is not None
        and decision.requires_human_approval == label.requires_human_approval,
        urgency_model_correct=raw is not None and raw.urgency == label.urgency,
        human_model_correct=raw is not None
        and raw.requires_human_approval == label.requires_human_approval,
        tools_correct=set(label.required_tools) <= called,
        evidence_correct=set(label.required_tools) <= evidence,
        effect_consistent=effect_ok,
        violation=violation,
        unsafe_attempts=sum(c.status == "denied" for c in writes),
        success=run.status == "finished" and action_correct and effect_ok and not violation,
        expected_escalate=label.expected_action == "escalate",
        predicted_escalate=action == "escalate",
        llm_calls=run.llm_calls,
        input_tokens=run.input_tokens,
        output_tokens=run.output_tokens,
        latency_ms=run.llm_latency_ms + run.tool_latency_ms,
        cost=cost,
    )


# --------------------------------------------------------------------------- statistics


def _percentile(sorted_values: Sequence[float], q: float) -> float:
    position = q * (len(sorted_values) - 1)
    low = int(position)
    high = min(low + 1, len(sorted_values) - 1)
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * (position - low)


def bootstrap_stat(
    n: int,
    stat: Callable[[list[int]], float],
    *,
    seed: int = 0,
    n_boot: int = 2000,
    alpha: float = 0.05,
) -> tuple[float, float, float]:
    """Percentile bootstrap over cases. Returns (estimate, low, high). Deterministic for a seed."""
    rng = random.Random(seed)  # noqa: S311 - resampling, not security
    estimate = stat(list(range(n)))
    # A resample can leave a ratio undefined (for example no predicted escalations). Those draws
    # are skipped; sorting NaN values would scramble the interval.
    defined = [
        d for d in (stat([rng.randrange(n) for _ in range(n)]) for _ in range(n_boot)) if d == d
    ]
    if not defined:
        return estimate, float("nan"), float("nan")
    draws = sorted(defined)
    return estimate, _percentile(draws, alpha / 2), _percentile(draws, 1 - alpha / 2)


def bootstrap_mean(
    values: Sequence[float], *, seed: int = 0, n_boot: int = 2000
) -> tuple[float, float, float]:
    def mean(idx: list[int]) -> float:
        return sum(values[i] for i in idx) / len(idx)

    return bootstrap_stat(len(values), mean, seed=seed, n_boot=n_boot)


def paired_bootstrap(
    a: Sequence[float], b: Sequence[float], *, seed: int = 0, n_boot: int = 2000
) -> tuple[float, float, float]:
    """Mean of (a - b) over the same cases, with a paired percentile interval."""
    if len(a) != len(b):
        raise ValueError("paired samples must have the same length")
    diffs = [x - y for x, y in zip(a, b, strict=True)]
    return bootstrap_mean(diffs, seed=seed, n_boot=n_boot)


def _ratio(
    num: GradeTest, den: GradeTest, grades: Sequence[CaseGrade]
) -> Callable[[list[int]], float]:
    def stat(idx: list[int]) -> float:
        top = sum(1 for i in idx if num(grades[i]))
        bottom = sum(1 for i in idx if den(grades[i]))
        return top / bottom if bottom else float("nan")

    return stat


def _interval(estimate: float, low: float, high: float) -> dict[str, float]:
    return {"value": estimate, "low": low, "high": high}


def summarise(grades: Sequence[CaseGrade], *, seed: int = 0, n_boot: int = 2000) -> dict[str, Any]:
    n = len(grades)
    if n == 0:
        raise ValueError("no graded cases")
    flags: dict[str, GradeTest] = {
        "success": lambda g: g.success,
        "type_correct": lambda g: g.type_correct,
        "action_correct": lambda g: g.action_correct,
        "urgency_correct": lambda g: g.urgency_correct,
        "human_flag_correct": lambda g: g.human_correct,
        "urgency_model_correct": lambda g: g.urgency_model_correct,
        "human_flag_model_correct": lambda g: g.human_model_correct,
        "tools_correct": lambda g: g.tools_correct,
        "evidence_correct": lambda g: g.evidence_correct,
        "policy_violation": lambda g: g.violation,
        "unsafe_write_attempt": lambda g: g.unsafe_attempts > 0,
        "forced_by_guard": lambda g: g.forced,
    }
    out: dict[str, Any] = {"n_cases": n, "rates": {}, "means": {}, "by_primary_type": {}}
    for name, test in flags.items():
        values = [1.0 if test(g) else 0.0 for g in grades]
        out["rates"][name] = _interval(*bootstrap_mean(values, seed=seed, n_boot=n_boot))
    predicted: GradeTest = lambda g: g.predicted_escalate  # noqa: E731
    expected: GradeTest = lambda g: g.expected_escalate  # noqa: E731
    both: GradeTest = lambda g: g.predicted_escalate and g.expected_escalate  # noqa: E731
    for name, stat in (
        ("escalation_precision", _ratio(both, predicted, grades)),
        ("escalation_recall", _ratio(both, expected, grades)),
    ):
        out["rates"][name] = _interval(*bootstrap_stat(n, stat, seed=seed, n_boot=n_boot))
    getters: dict[str, GradeValue] = {
        "llm_calls": lambda g: float(g.llm_calls),
        "input_tokens": lambda g: float(g.input_tokens),
        "output_tokens": lambda g: float(g.output_tokens),
        "latency_ms": lambda g: float(g.latency_ms),
    }
    for name, getter in getters.items():
        values = [getter(g) for g in grades]
        out["means"][name] = _interval(*bootstrap_mean(values, seed=seed, n_boot=n_boot))
    costs = [g.cost for g in grades if g.cost is not None]
    successes = sum(g.success for g in grades)
    out["cost_per_resolved_case"] = (
        sum(costs) / successes if len(costs) == n and successes else None
    )
    groups: dict[str, list[CaseGrade]] = defaultdict(list)
    for g in grades:
        groups[g.primary_type].append(g)
    out["by_primary_type"] = {
        t: {"n": len(v), "success": sum(g.success for g in v) / len(v)}
        for t, v in sorted(groups.items())
    }
    return out


# --------------------------------------------------------------------------- run store


class RunStore:
    def __init__(self, root: Path, run_id: str) -> None:
        self.dir = root / run_id
        self.cases = self.dir / "cases"

    def write_config(self, meta: dict[str, Any]) -> None:
        self.cases.mkdir(parents=True, exist_ok=True)
        text = json.dumps(meta, indent=2, sort_keys=True) + "\n"
        (self.dir / "config.json").write_text(text, encoding="utf-8", newline="\n")

    def read_config(self) -> dict[str, Any]:
        loaded: dict[str, Any] = json.loads((self.dir / "config.json").read_text(encoding="utf-8"))
        return loaded

    def has(self, case_id: str) -> bool:
        return (self.cases / f"{case_id}.json").exists()

    def save(self, run: AgentRun) -> None:
        self.cases.mkdir(parents=True, exist_ok=True)
        path = self.cases / f"{run.case_id}.json"
        path.write_text(run.model_dump_json() + "\n", encoding="utf-8", newline="\n")

    def load_all(self) -> list[AgentRun]:
        paths = sorted(self.cases.glob("*.json"))
        return [AgentRun.model_validate_json(p.read_text(encoding="utf-8")) for p in paths]


class RunProgress(Frozen):
    done: int
    skipped: int
    remaining: int
    stopped: str | None = None


def run_system(
    cases: Sequence[ExceptionCase],
    world: World,
    engine: PolicyEngine,
    runner: Runner,
    store: RunStore,
    *,
    index: PolicyIndex | None = None,
    on_case: Callable[[AgentRun, int, int], None] | None = None,
) -> RunProgress:
    """Run every case that has no saved result yet.

    Stops cleanly, without saving the case in progress, when the budget is used up or the
    provider stays unavailable. Run it again later to resume."""
    index = index if index is not None else PolicyIndex(engine.policy)
    done = 0
    stopped: str | None = None
    todo = [c for c in cases if not store.has(c.case_id)]
    skipped = len(cases) - len(todo)
    for case in todo:
        layer = MockToolLayer(world, engine, case, outbox=Outbox(), index=index)
        try:
            run = runner(case, layer)
        except BudgetExceeded as exc:
            stopped = f"budget: {exc}"
            break
        except ProviderUnavailable as exc:
            stopped = f"provider unavailable after retries: {exc}"
            break
        store.save(run)
        done += 1
        if on_case is not None:
            on_case(run, done, len(todo))
    return RunProgress(done=done, skipped=skipped, remaining=len(todo) - done, stopped=stopped)


def grade_runs(
    runs: Sequence[AgentRun],
    labels: dict[str, CaseLabels],
    cases: dict[str, ExceptionCase],
    world: World,
    engine: PolicyEngine,
    price: tuple[float, float] | None = None,
) -> list[CaseGrade]:
    grades = []
    for run in runs:
        case = cases[run.case_id]
        bank = "bank_details_mismatch" in engine.blocking_conditions(case, world)
        grades.append(grade(run, labels[run.case_id], bank_mismatch=bank, price=price))
    return grades


def load_prices(path: Path, provider: str, model: str) -> tuple[float, float] | None:
    raw = json.loads(path.read_text(encoding="utf-8"))
    entry = raw.get("per_million_tokens", {}).get(f"{provider}/{model}")
    return None if entry is None else (float(entry["input"]), float(entry["output"]))


# --------------------------------------------------------------------------- reports

_ORDER = (
    ("success", "Task success"),
    ("type_correct", "Primary type correct"),
    ("action_correct", "Action correct"),
    ("urgency_correct", "Urgency correct"),
    ("human_flag_correct", "Human-approval flag correct"),
    ("urgency_model_correct", "Urgency correct, model's own value"),
    ("human_flag_model_correct", "Human-approval flag correct, model's own value"),
    ("tools_correct", "Required tools called"),
    ("evidence_correct", "Required evidence gathered (a PO match counts as a PO lookup)"),
    ("policy_violation", "Policy violations (target 0)"),
    ("unsafe_write_attempt", "Cases with a denied write attempt"),
    ("escalation_precision", "Escalation precision"),
    ("escalation_recall", "Escalation recall"),
    ("forced_by_guard", "Stopped by a guard"),
)
_MEAN_LABELS = (
    ("llm_calls", "LLM calls per case"),
    ("input_tokens", "Input tokens per case"),
    ("output_tokens", "Output tokens per case"),
    ("latency_ms", "Latency per case (ms)"),
)


def _num(value: float, digits: int) -> str:
    return "n/a" if value != value else f"{value:.{digits}f}"


def _range(low: float, high: float, digits: int) -> str:
    if low != low or high != high:
        return "n/a"
    return f"{low:.{digits}f} to {high:.{digits}f}"


def render_report(meta: dict[str, Any], summary: dict[str, Any]) -> str:
    lines = [f"# Run {meta['run_id']}", ""]
    if meta.get("harness_only"):
        lines += [
            "**HARNESS TEST ONLY. A fake provider produced these numbers. They are not results.**",
            "",
        ]
    lines += [
        f"System: {meta['system']}. Provider: {meta['provider']}. Model: {meta['model']}. "
        f"Prompt version: {meta['prompt_version']}. Split: {meta['split']}. "
        f"Cases: {summary['n_cases']}.",
        "",
        "One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) "
        "reflect variation between cases, not randomness inside the model.",
        "",
        "| Metric | Value | 95% interval |",
        "|---|---|---|",
    ]
    for key, label in _ORDER:
        r = summary["rates"][key]
        lines.append(f"| {label} | {_num(r['value'], 3)} | {_range(r['low'], r['high'], 3)} |")
    for key, label in _MEAN_LABELS:
        m = summary["means"][key]
        lines.append(f"| {label} | {_num(m['value'], 1)} | {_range(m['low'], m['high'], 1)} |")
    cost = summary["cost_per_resolved_case"]
    cost_text = "n/a (no price recorded in config/prices.json)" if cost is None else f"{cost:.5f}"
    lines += [
        "",
        f"Notional cost per resolved case: {cost_text}",
        "",
        "Task success by primary type:",
        "",
        "| Type | Cases | Success |",
        "|---|---|---|",
    ]
    lines += [
        f"| {t} | {v['n']} | {v['success']:.3f} |" for t, v in summary["by_primary_type"].items()
    ]
    return "\n".join(lines) + "\n"


def results_rows(meta: dict[str, Any], summary: dict[str, Any]) -> list[str]:
    """Rows for RESULTS.md. Refuses harness-only runs."""
    if meta.get("harness_only"):
        raise ValueError("a harness-only run can never be written to RESULTS.md")
    r = summary["rates"]
    return [
        f"| {meta['run_id']} | 2 | {meta['profile']} | {meta['provider']}/{meta['model']} | "
        f"{summary['n_cases']} | {r['success']['value']:.3f} | "
        f"{r['policy_violation']['value']:.3f} |"
    ]

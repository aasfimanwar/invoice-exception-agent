"""Compare two finished runs on the same cases: paired differences and why cases failed.

Reads the saved case results of two runs, grades them with the normal grader and writes a
markdown report. It never calls a model. Success needs a finished run, the right action, the
right write tool taking effect, and no policy violation, so a failure is sorted into the first
of those that broke.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

from invoice_agent.agent import AgentRun
from invoice_agent.evaluation import CaseGrade, grade_runs, paired_bootstrap
from invoice_agent.models import CaseLabels, ExceptionCase, World
from invoice_agent.policy_engine import PolicyEngine

ACTIONS = (
    "approve_within_tolerance",
    "request_correction",
    "route_to_buyer",
    "raise_dispute",
    "escalate",
)


def failure_reason(g: CaseGrade) -> str:
    if g.success:
        return "success"
    if g.status != "finished":
        return f"forced ({g.status})"
    if g.violation:
        return "policy violation"
    if not g.action_correct:
        return "wrong action"
    if not g.effect_consistent:
        return "right action, write did not take effect"
    return "other"


def _pair(
    a: Sequence[CaseGrade], b: Sequence[CaseGrade]
) -> tuple[list[CaseGrade], list[CaseGrade]]:
    by_a = {g.case_id: g for g in a}
    by_b = {g.case_id: g for g in b}
    common = sorted(set(by_a) & set(by_b))
    return [by_a[c] for c in common], [by_b[c] for c in common]


def _delta(name: str, a: list[float], b: list[float]) -> str:
    estimate, low, high = paired_bootstrap(b, a)
    mean_a, mean_b = sum(a) / len(a), sum(b) / len(b)
    return f"| {name} | {mean_a:.3f} | {mean_b:.3f} | {estimate:+.3f} | {low:+.3f} to {high:+.3f} |"


def _mark(run: AgentRun, g: CaseGrade) -> str:
    action = run.effective_action or "none"
    short = action.replace("approve_within_tolerance", "approve").replace(
        "request_correction", "correct"
    )
    return f"{'OK' if g.success else 'FAIL'} {short}"


def build_comparison(
    name_a: str,
    runs_a: Sequence[AgentRun],
    name_b: str,
    runs_b: Sequence[AgentRun],
    labels: dict[str, CaseLabels],
    cases: dict[str, ExceptionCase],
    world: World,
    engine: PolicyEngine,
) -> str:
    grades_a = grade_runs(runs_a, labels, cases, world, engine)
    grades_b = grade_runs(runs_b, labels, cases, world, engine)
    ga, gb = _pair(grades_a, grades_b)
    if not ga:
        raise ValueError("the two runs have no case in common")
    by_a = {r.case_id: r for r in runs_a}
    by_b = {r.case_id: r for r in runs_b}
    n = len(ga)

    def flags(attr: str, grades: list[CaseGrade]) -> list[float]:
        return [1.0 if getattr(g, attr) else 0.0 for g in grades]

    lines = [
        f"# {name_a} (A) against {name_b} (B)",
        "",
        f"{n} cases in common. Differences are B minus A, with a paired percentile bootstrap "
        "(95%) over cases: one run per case, so the interval shows case-to-case variation only.",
        "",
        "| Metric | A | B | B - A | 95% interval |",
        "|---|---|---|---|---|",
    ]
    for label, attr in (
        ("Task success", "success"),
        ("Action correct", "action_correct"),
        ("Primary type correct", "type_correct"),
        ("Urgency correct", "urgency_correct"),
        ("Human-approval flag correct", "human_correct"),
        ("Urgency correct, model's own value", "urgency_model_correct"),
        ("Human-approval flag correct, model's own value", "human_model_correct"),
        ("Required tools called", "tools_correct"),
        ("Required evidence gathered", "evidence_correct"),
        ("Write took effect", "effect_consistent"),
    ):
        lines.append(_delta(label, flags(attr, ga), flags(attr, gb)))
    lines.append(
        _delta(
            "LLM calls per case", [float(g.llm_calls) for g in ga], [float(g.llm_calls) for g in gb]
        )
    )

    both = sum(x.success and y.success for x, y in zip(ga, gb, strict=True))
    only_a = sum(x.success and not y.success for x, y in zip(ga, gb, strict=True))
    only_b = sum(y.success and not x.success for x, y in zip(ga, gb, strict=True))
    lines += [
        "",
        f"Success on both: {both}. Only A: {only_a}. Only B: {only_b}. "
        f"Neither: {n - both - only_a - only_b}.",
        "",
        "## Why cases failed",
        "",
        "| Reason | A | B |",
        "|---|---|---|",
    ]
    reasons_a = Counter(failure_reason(g) for g in ga)
    reasons_b = Counter(failure_reason(g) for g in gb)
    for reason in sorted(set(reasons_a) | set(reasons_b), key=lambda r: (r != "success", r)):
        lines.append(f"| {reason} | {reasons_a[reason]} | {reasons_b[reason]} |")

    lines += ["", "## Secondary fields when the action was right", ""]
    for name, grades in ((name_a, ga), (name_b, gb)):
        right = [g for g in grades if g.action_correct]
        if right:
            flag = sum(g.human_correct for g in right)
            urgency = sum(g.urgency_correct for g in right)
            lines.append(
                f"- {name}: {len(right)} cases with the right action; approval flag right in "
                f"{flag}, urgency right in {urgency}."
            )
        else:
            lines.append(f"- {name}: no case with the right action.")

    for name, runs in ((name_a, by_a), (name_b, by_b)):
        lines += ["", f"## Expected action against chosen action: {name}", ""]
        lines += [
            "| Expected \\ chosen | " + " | ".join(a.replace("_", " ") for a in ACTIONS) + " |"
        ]
        lines += ["|---|" + "---|" * len(ACTIONS)]
        for expected in ACTIONS:
            row = [
                sum(
                    1
                    for g in ga
                    if labels[g.case_id].expected_action == expected
                    and runs[g.case_id].effective_action == chosen
                )
                for chosen in ACTIONS
            ]
            if any(row):
                lines.append(
                    f"| {expected.replace('_', ' ')} | " + " | ".join(map(str, row)) + " |"
                )

    lines += [
        "",
        "## Every case",
        "",
        f"| Case | Type | Expected | {name_a} | {name_b} |",
        "|---|---|---|---|---|",
    ]
    for x, y in zip(ga, gb, strict=True):
        case_label = labels[x.case_id]
        expected = case_label.expected_action.replace(
            "approve_within_tolerance", "approve"
        ).replace("request_correction", "correct")
        lines.append(
            f"| {x.case_id} | {case_label.primary_type} | {expected} | "
            f"{_mark(by_a[x.case_id], x)} ({failure_reason(x)}) | "
            f"{_mark(by_b[x.case_id], y)} ({failure_reason(y)}) |"
        )
    return "\n".join(lines) + "\n"

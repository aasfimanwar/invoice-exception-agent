"""Where does a multi-agent run go wrong? A stage-by-stage view of saved runs (no model calls).

Each role's last valid reply is read back from the saved transcript. The report shows whether
triage named the true exception type, whether the investigator reported it, and whether the
resolver chose the right action, with the stage before it as the condition. That separates "the
first stage misled the others" from "a later stage misjudged".
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Sequence
from typing import Any

from invoice_agent.agent import AgentRun, extract_json
from invoice_agent.models import CaseLabels

_TAG = re.compile(r"^\[(triage|investigator|resolver|supervisor)\] (.*)$", re.S)
_FINISH = {
    "triage": "triage",
    "investigator": "report",
    "resolver": "propose",
    "supervisor": "verdict",
}


def stage_outputs(run: AgentRun) -> dict[str, dict[str, Any]]:
    """The last valid finishing reply of each role in this run."""
    found: dict[str, dict[str, Any]] = {}
    for message in run.transcript:
        if message.role != "assistant":
            continue
        tagged = _TAG.match(message.content)
        if tagged is None:
            continue
        role = tagged.group(1)
        try:
            body = extract_json(tagged.group(2))
        except ValueError:
            continue
        if isinstance(body, dict) and body.get("type") == _FINISH[role]:
            found[role] = body
    return found


def _rate(hit: int, total: int) -> str:
    return f"{hit} of {total}" if total else "n/a"


def build_stage_report(name: str, runs: Sequence[AgentRun], labels: dict[str, CaseLabels]) -> str:
    rows: list[dict[str, Any]] = []
    for run in sorted(runs, key=lambda r: r.case_id):
        label = labels[run.case_id]
        out = stage_outputs(run)
        suspected = list(out.get("triage", {}).get("suspected_types", []))
        reported = out.get("investigator", {}).get("primary_type")
        chosen = run.effective_action
        rows.append(
            {
                "case": run.case_id,
                "type": label.primary_type,
                "expected": label.expected_action,
                "suspected": suspected,
                "reported": reported,
                "chosen": chosen,
                "verdict": out.get("supervisor", {}).get("verdict"),
                "triage_has_true": label.primary_type in suspected,
                "type_ok": reported == label.primary_type,
                "action_ok": chosen == label.expected_action and run.status == "finished",
                "forced": run.status != "finished",
            }
        )
    n = len(rows)
    has_triage = any(r["suspected"] for r in rows)

    def count(predicate: Any, rows_: list[dict[str, Any]]) -> int:
        return sum(1 for r in rows_ if predicate(r))

    with_true = [r for r in rows if r["triage_has_true"]]
    without_true = [r for r in rows if not r["triage_has_true"]]
    type_right = [r for r in rows if r["type_ok"]]
    type_wrong = [r for r in rows if not r["type_ok"]]
    lines = [
        f"# Stage report: {name}",
        "",
        f"{n} cases. Each stage is read from the saved transcript."
        + ("" if has_triage else " This run has no triage stage."),
        "",
        "| Stage | Result |",
        "|---|---|",
        *(
            [f"| Triage named the true type among its suspects | {_rate(len(with_true), n)} |"]
            if has_triage
            else []
        ),
        f"| Investigator reported the true type, overall | {_rate(len(type_right), n)} |",
        *(
            [
                "| Investigator right, when triage had the true type | "
                f"{_rate(count(lambda r: r['type_ok'], with_true), len(with_true))} |",
                "| Investigator right, when triage missed the true type | "
                f"{_rate(count(lambda r: r['type_ok'], without_true), len(without_true))} |",
            ]
            if has_triage
            else []
        ),
        "| Resolver chose the right action, overall | "
        f"{_rate(count(lambda r: r['action_ok'], rows), n)} |",
        "| Resolver right, when the investigator reported the true type | "
        f"{_rate(count(lambda r: r['action_ok'], type_right), len(type_right))} |",
        "| Resolver right, when the investigator reported another type | "
        f"{_rate(count(lambda r: r['action_ok'], type_wrong), len(type_wrong))} |",
        f"| Cases stopped by a guard | {count(lambda r: r['forced'], rows)} |",
    ]
    verdicts = Counter(r["verdict"] for r in rows if r["verdict"])
    if verdicts:
        lines += [
            "",
            "Supervisor verdicts: "
            + ", ".join(f"{k} {v}" for k, v in sorted(verdicts.items()))
            + ".",
        ]
    lines += [
        "",
        "## Every case",
        "",
        "| Case | True type | Triage suspected | Investigator reported | Expected | Chosen "
        "| Supervisor |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        mark = "ok" if r["action_ok"] else "WRONG"
        lines.append(
            f"| {r['case']} | {r['type']} | {', '.join(r['suspected']) or '-'} | "
            f"{r['reported'] or '-'} | {r['expected']} | {r['chosen']} ({mark}) | "
            f"{r['verdict'] or '-'} |"
        )
    return "\n".join(lines) + "\n"


def stage_json(runs: Sequence[AgentRun]) -> str:
    """Machine-readable form of the stage outputs, for tests and later tables."""
    return json.dumps({r.case_id: stage_outputs(r) for r in runs}, sort_keys=True)

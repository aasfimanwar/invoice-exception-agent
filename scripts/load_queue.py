"""Load a saved run into the approval queue. No model calls.

load_queue.py --runs <run id> [--scores runs/<id>/scores.json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from invoice_agent.agent import ACTION_TOOL
from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.evaluation import RunStore
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.store import Store
from invoice_agent.tools import MockToolLayer


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True)
    p.add_argument("--scores", type=Path)
    p.add_argument("--db", type=Path, default=REPO_ROOT / "runs" / "_local" / "queue.sqlite")
    args = p.parse_args()

    dataset, engine, store = load_dataset(), PolicyEngine(), Store(args.db)
    locked = set(load_split().test)
    cases = {c.case_id: c for c in dataset.cases}
    config_path = REPO_ROOT / "config" / "confidence.json"
    threshold = (
        json.loads(config_path.read_text(encoding="utf-8"))["threshold"]
        if config_path.exists()
        else None
    )
    scores = json.loads(args.scores.read_text(encoding="utf-8")) if args.scores else {}
    added = automated = 0
    for run in RunStore(REPO_ROOT / "runs", args.runs).load_all():
        if run.case_id in locked:
            raise SystemExit("refusing to load test cases")
        case = cases[run.case_id]
        layer = MockToolLayer(dataset.world, engine, case)
        verdicts = {
            action: layer._gate(tool)[0]  # the same gate the agents' writes go through
            for action, tool in ACTION_TOOL.items()
            if tool
        }
        action = run.effective_action or "escalate"
        score = scores.get(run.case_id)
        automatic = (
            threshold is not None
            and score is not None
            and score >= threshold
            and run.decision is not None
            and not run.decision.requires_human_approval
            and verdicts.get(action) == "allowed"
        )
        item = {
            "case_id": case.case_id,
            "gross": str(case.invoice.gross_total),
            "supplier": case.invoice.supplier_id,
            "action": action,
            "score": score,
            "tier": engine.approver_tier(case.invoice.gross_total),
            "rationale": run.decision.rationale if run.decision else (run.error or ""),
            "allowed_actions": [a for a, v in verdicts.items() if v != "denied"],
            "blocking": list(engine.blocking_conditions(case, dataset.world)),
            "tool_calls": [c.model_dump(mode="json") for c in run.tool_calls],
        }
        if store.add(item, automatic=automatic):
            added += 1
            automated += automatic
    print(f"added {added}; automatic {automated}; waiting for a person {added - automated}")


if __name__ == "__main__":
    main()

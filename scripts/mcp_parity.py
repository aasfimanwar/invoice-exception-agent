"""Replay the tool calls saved in a run through the direct layer and through MCP; compare.

    uv run python scripts/mcp_parity.py --runs p4-multi-dev

No model calls and no quota. For every saved case, the same calls go to a fresh direct layer and
to a fresh layer behind an in-process MCP server. Results, outbox and audit trail must be equal.
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from typing import Any

from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.mcp_tools import McpToolLayer, build_server
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.tools import MockToolLayer, PolicyIndex


def _state(layer: MockToolLayer) -> dict[str, Any]:
    return {
        "outbox": [r.model_dump(mode="json") for r in layer.outbox.records],
        "audit": [e.model_dump(mode="json") for e in layer.audit.events],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", required=True)
    args = parser.parse_args()

    dataset, engine = load_dataset(), PolicyEngine()
    index = PolicyIndex(engine.policy)
    cases = {c.case_id: c for c in dataset.cases}
    clock = lambda: datetime(2026, 1, 1, tzinfo=UTC)  # noqa: E731

    n_cases = n_calls = 0
    problems: list[str] = []
    for run in RunStore(REPO_ROOT / "runs", args.runs).load_all():
        case = cases[run.case_id]
        direct = MockToolLayer(dataset.world, engine, case, clock=clock, index=index)
        wrapped = MockToolLayer(dataset.world, engine, case, clock=clock, index=index)
        with McpToolLayer(build_server(wrapped)) as over_mcp:
            for rec in run.tool_calls:
                a = direct.call(rec.tool, dict(rec.arguments)).model_dump(mode="json")
                b = over_mcp.call(rec.tool, dict(rec.arguments)).model_dump(mode="json")
                n_calls += 1
                if a != b:
                    problems.append(f"{run.case_id} {rec.tool}: results differ")
        if _state(direct) != _state(wrapped):
            problems.append(f"{run.case_id}: outbox or audit trail differ")
        n_cases += 1

    if n_cases == 0 or n_calls == 0:
        sys.exit(f"no saved cases or tool calls found for run '{args.runs}'")

    lines = [
        f"# MCP parity: {args.runs}",
        "",
        f"Replayed {n_calls} saved tool calls from {n_cases} cases through the direct tool layer "
        "and through an in-process MCP server. Compared every result, the outbox and the audit "
        "trail. No model calls.",
        "",
        f"Differences: {len(problems)}",
        *[f"- {p}" for p in problems],
    ]
    out = REPO_ROOT / "runs" / args.runs / "mcp_parity.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

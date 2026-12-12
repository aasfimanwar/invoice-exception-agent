"""Compare two finished runs case by case (no model calls).

uv run python scripts/compare_runs.py --a p2-lite-dev30 --b p3-lite-dev30-r2
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from invoice_agent.compare import build_comparison
from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.policy_engine import PolicyEngine


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a", required=True, help="run id of the first run (the baseline)")
    parser.add_argument("--b", required=True, help="run id of the second run")
    parser.add_argument("--runs-root", type=Path, default=Path("runs"))
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    dataset = load_dataset()
    runs_a = RunStore(args.runs_root, args.a).load_all()
    runs_b = RunStore(args.runs_root, args.b).load_all()
    if not runs_a or not runs_b:
        print("one of the runs has no saved cases", file=sys.stderr)
        return 1
    text = build_comparison(
        args.a,
        runs_a,
        args.b,
        runs_b,
        {lb.case_id: lb for lb in dataset.labels},
        {c.case_id: c for c in dataset.cases},
        dataset.world,
        PolicyEngine(),
    )
    out = args.out if args.out is not None else args.runs_root / f"compare_{args.a}_vs_{args.b}.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(text)
    print(f"written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

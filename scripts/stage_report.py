"""Show where a saved multi-agent run goes wrong, stage by stage (no model calls).

uv run python scripts/stage_report.py --run p3b-multi-nosup-dev30-r2
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from invoice_agent.evalset import load_dataset
from invoice_agent.evaluation import RunStore
from invoice_agent.stages import build_stage_report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--runs-root", type=Path, default=Path("runs"))
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    runs = RunStore(args.runs_root, args.run).load_all()
    if not runs:
        print("that run has no saved cases", file=sys.stderr)
        return 1
    dataset = load_dataset()
    text = build_stage_report(args.run, runs, {lb.case_id: lb for lb in dataset.labels})
    out = args.out if args.out is not None else args.runs_root / f"stages_{args.run}.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(text)
    print(f"written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

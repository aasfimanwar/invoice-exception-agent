"""Check that every case's first (triage) request has a recording; explain any that does not.

uv run python scripts/check_recordings.py --provider gemini --model gemini-3.1-flash-lite
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from invoice_agent.evalset import load_dataset, load_split, select
from invoice_agent.replaycheck import check_triage_requests
from invoice_agent.roles import MultiConfig


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--split", default="dev_subset")
    parser.add_argument("--recordings-dir", type=Path, default=Path("recordings"))
    args = parser.parse_args()
    dataset = load_dataset()
    view = select(dataset, load_split(), args.split)
    cases = sorted(view.cases, key=lambda c: c.case_id)
    model_part = re.sub(r"[^A-Za-z0-9._-]+", "_", args.model)
    path = args.recordings_dir / f"{args.provider}__{model_part}.jsonl"
    config = MultiConfig(provider=args.provider, model=args.model)
    results = check_triage_requests(path, cases, config)
    missing = [r for r in results if not r.present]
    print(f"{len(results) - len(missing)} of {len(results)} triage requests are recorded ({path})")
    for item in missing:
        print(f"  {item.case_id}: {item.note}")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())

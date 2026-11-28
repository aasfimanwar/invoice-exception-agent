"""Validate the filled label sheet. With --report, compare with the generator and write the report.

Without --report the script is blind: it checks the format and progress only, so you never see
the generator's labels while you are still labelling.
"""

from __future__ import annotations

import argparse

from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.labelkit import agreement_report, read_sheet, to_hand_labels, validate_sheet
from invoice_agent.policy_file import REPO_ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="write docs/LABEL_QUALITY.md")
    args = parser.parse_args()
    split = load_split()
    rows = read_sheet(REPO_ROOT / "labelling" / "hand_label_sheet.csv")
    problems, filled = validate_sheet(rows, split.hand_label_subset)
    total = len(split.hand_label_subset)
    print(f"Filled and valid rows: {filled} of {total}.")
    for problem in problems:
        print(f"  problem: {problem}")
    if args.report:
        if problems or filled != total:
            print("Fix the problems and complete every row before running --report.")
            return 1
        report = agreement_report(to_hand_labels(rows), load_dataset().labels)
        (REPO_ROOT / "docs" / "LABEL_QUALITY.md").write_text(report, encoding="utf-8", newline="\n")
        print("Wrote docs/LABEL_QUALITY.md. Do not edit your labels after reading it.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

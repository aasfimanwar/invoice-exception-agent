"""Write the hand-label kit (evidence pack and blank sheet) into labelling/."""

from __future__ import annotations

from invoice_agent.evalset import DEFAULT_SPLIT_SEED, load_dataset, load_split
from invoice_agent.labelkit import render_kit, write_sheet
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT


def main() -> int:
    out = REPO_ROOT / "labelling"
    out.mkdir(exist_ok=True)
    pack, ids = render_kit(load_dataset(), load_split(), PolicyEngine(), DEFAULT_SPLIT_SEED)
    (out / "hand_label_cases.md").write_text(pack, encoding="utf-8", newline="\n")
    sheet = out / "hand_label_sheet.csv"
    if sheet.exists():
        print(f"{sheet.name} already exists and was NOT overwritten (it may hold your labels).")
    else:
        write_sheet(ids, sheet)
        print(f"Wrote blank {sheet.name} with {len(ids)} cases.")
    print(f"Wrote hand_label_cases.md ({len(ids)} cases).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

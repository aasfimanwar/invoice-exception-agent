# How to hand-label the 60 cases

Why: the generator's labels and the runtime gate share one policy engine. Your labels are the
independent check. You apply the written policy by hand, and we report how often you and the
generator agree (`docs/LABEL_QUALITY.md`). This takes a few hours. Do it in sessions.

## Rules that keep the check honest

1. Use only `docs/POLICY.md`, `docs/TAXONOMY.md` and the evidence in `hand_label_cases.md`.
2. Do not open `data/synthetic/labels.jsonl`, `data/synthetic/split.json`, the generator or the
   engine code, and do not run the dataset tests while you are labelling.
3. The evidence for each case is exactly what the agent's read tools return. Nothing else is known.
4. Do not change a label after you have read `docs/LABEL_QUALITY.md`. If you later find a genuine
   mistake of your own, note it in the `notes` column and tell me.

## What to fill in, in `hand_label_sheet.csv`

| Column | Allowed values |
|---|---|
| `primary_type` | price_mismatch, missing_po, duplicate_invoice, wrong_supplier_details, quantity_mismatch, partial_delivery |
| `expected_action` | approve_within_tolerance, request_correction, route_to_buyer, raise_dispute, escalate |
| `urgency` | critical, high, normal, low |
| `requires_human_approval` | yes, no |
| `notes` | optional free text: doubts, or how you read an unclear rule |

Open the sheet in VS Code or Excel. If you use Excel, save as CSV (UTF-8) and keep the header row.

## How to decide

- **primary_type**: when several issues are present, the highest of this list is primary:
  wrong_supplier_details, duplicate_invoice, missing_po, partial_delivery, quantity_mismatch,
  price_mismatch. Look for every issue, not only the one the system message mentions. The system
  message can be vague or wrong.
- **expected_action**: apply the rules in `docs/POLICY.md`. An approval needs every issue to
  resolve to an approval. Otherwise the first issue in the list above whose rule is not an
  approval decides. If the rule says a human decides (conflicting evidence, missing record,
  no matching rule), the action is `escalate`.
- **urgency**: days from the case date to the due date. Critical is 2 or fewer (or overdue), high
  is 3 to 5, normal is 6 to 14, low is more than 14.
- **requires_human_approval**: `yes` when the policy needs a person to approve the action: every
  `raise_dispute`, every `escalate`, an approval above the auto-approve limit or for a watchlist
  supplier, and any bank-detail mismatch. Otherwise `no`.

If you are unsure how to read a rule, choose the most literal reading and say so in `notes`.
Unclear rules are useful findings. They get logged, not hidden.

## When you are done

1. Check the format (this does not show the generator's labels):

       uv run python scripts/check_hand_labels.py

2. When all 60 rows are valid, write the agreement report once:

       uv run python scripts/check_hand_labels.py --report

3. Commit `labelling/hand_label_sheet.csv` and `docs/LABEL_QUALITY.md`, then send me the report.

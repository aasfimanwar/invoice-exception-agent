# Label quality: findings and limits

Written by hand beside `docs/LABEL_QUALITY.md`, which is generated and is not edited. Numbers in the
tables come from that report unless marked as derived.

## How the hand labels were made

The 60 hand labels were drafted by an AI assistant at the owner's request, from `docs/POLICY.md`,
`docs/TAXONOMY.md` and the evidence pack. The owner is to review the flagged rows; until that is
recorded here, they are AI-drafted and not human-reviewed. Every `notes` cell starts with
`[AI-drafted]`. They are not human ground truth. The assistant had seen the generator's expected
actions for the 30 `dev_subset` cases in earlier comparison tables, so agreement on those cases is
not independent. It disagreed with the generator on three of them.

## Agreement as generated

| Field | Agreement |
|---|---|
| primary_type | 56 of 60 |
| expected_action | 56 of 60 |
| urgency | 60 of 60 |
| requires_human_approval | 58 of 60 |

Derived from the disagreement table: 27 of 30 on the cases the labeller had seen, 29 of 30 on the other 30.

## Disagreements

| Case | Cause | Finding |
|---|---|---|
| C-0216 | Labeller error | Line 1 billed 6 against 5 ordered and received (QM-4, request_correction). The label was kept unchanged under the labelling rules and a note was added. If the slip is corrected, agreement would be 57 of 60 on type and on action. This figure is reported only as an adjustment, not as the measured agreement. |
| C-0132, C-0185 | Rule ambiguity (F1) | The quoted PO is not in the system. The generator applies the "PO record unavailable" escalation of the case's type (PD-E2, QM-E2). The labeller used `missing_po`. |
| C-0115 | Rule ambiguity (F2) | A second master record has an identical normalised name. The generator treats the exact duplicate (DU-1). The labeller applied SD-3. |

## Findings for the policy (no change made in Phase 3)

- **F1:** `po_record_unavailable` includes "the PO is not in the system", while `missing_po` is
  defined as an invalid PO reference. The policy should say which type is primary when the quoted
  PO does not exist and other issues are present.
- **F2:** `supplier_name_matches_other_master_record` does not say what happens when the invoice name
  matches the booked supplier and also another record. The policy should say whether SD-3 applies.
- **F3:** Windows and tolerances behave as inclusive in the generator (90 days, 7 days, 2.0%). The hand
  labels on four boundary cases (C-0214, C-0137, C-0242, C-0087) read them as inclusive and agree with the
  generator. The policy text should say "inclusive".

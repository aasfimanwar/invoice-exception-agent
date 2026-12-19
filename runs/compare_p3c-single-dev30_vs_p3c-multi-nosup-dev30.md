# p3c-single-dev30 (A) against p3c-multi-nosup-dev30 (B)

30 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.533 | 0.500 | -0.033 | -0.233 to +0.167 |
| Action correct | 0.533 | 0.500 | -0.033 | -0.233 to +0.167 |
| Primary type correct | 0.733 | 0.833 | +0.100 | +0.000 to +0.233 |
| Urgency correct | 1.000 | 1.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.833 | 0.700 | -0.133 | -0.300 to +0.000 |
| Urgency correct, model's own value | 0.667 | 0.800 | +0.133 | +0.000 to +0.300 |
| Human-approval flag correct, model's own value | 0.567 | 0.700 | +0.133 | +0.000 to +0.300 |
| Required tools called | 0.333 | 0.400 | +0.067 | -0.133 to +0.267 |
| Required evidence gathered | 0.833 | 0.867 | +0.033 | -0.133 to +0.200 |
| Write took effect | 0.567 | 0.533 | -0.033 | -0.233 to +0.167 |
| LLM calls per case | 3.300 | 5.733 | +2.433 | +2.100 to +2.700 |

Success on both: 11. Only A: 5. Only B: 4. Neither: 10.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 16 | 15 |
| wrong action | 14 | 15 |

## Secondary fields when the action was right

- p3c-single-dev30: 16 cases with the right action; approval flag right in 16, urgency right in 16.
- p3c-multi-nosup-dev30: 15 cases with the right action; approval flag right in 15, urgency right in 15.

## Expected action against chosen action: p3c-single-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 6 | 0 | 0 | 0 | 2 |
| request correction | 1 | 2 | 3 | 0 | 0 |
| route to buyer | 0 | 1 | 3 | 0 | 0 |
| raise dispute | 0 | 0 | 2 | 4 | 0 |
| escalate | 1 | 1 | 2 | 1 | 1 |

## Expected action against chosen action: p3c-multi-nosup-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 3 | 0 | 3 | 0 | 2 |
| request correction | 0 | 4 | 2 | 0 | 0 |
| route to buyer | 0 | 1 | 1 | 0 | 2 |
| raise dispute | 0 | 0 | 2 | 4 | 0 |
| escalate | 1 | 1 | 1 | 0 | 3 |

## Every case

| Case | Type | Expected | p3c-single-dev30 | p3c-multi-nosup-dev30 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0043 | wrong_supplier_details | escalate | FAIL approve (wrong action) | OK escalate (success) |
| C-0052 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0063 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0075 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0096 | partial_delivery | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0113 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0122 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | OK escalate (success) |
| C-0139 | wrong_supplier_details | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0155 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | OK correct (success) |
| C-0175 | partial_delivery | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0178 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0182 | duplicate_invoice | escalate | FAIL raise_dispute (wrong action) | FAIL approve (wrong action) |
| C-0185 | quantity_mismatch | escalate | FAIL route_to_buyer (wrong action) | OK escalate (success) |
| C-0188 | missing_po | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0214 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0226 | price_mismatch | correct | FAIL approve (wrong action) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0250 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0253 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

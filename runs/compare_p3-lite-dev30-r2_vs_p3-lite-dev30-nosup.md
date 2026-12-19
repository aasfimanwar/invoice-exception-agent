# p3-lite-dev30-r2 (A) against p3-lite-dev30-nosup (B)

30 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.500 | 0.467 | -0.033 | -0.133 to +0.067 |
| Action correct | 0.500 | 0.467 | -0.033 | -0.133 to +0.067 |
| Primary type correct | 0.800 | 0.800 | +0.000 | +0.000 to +0.000 |
| Urgency correct | 0.633 | 0.633 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.433 | 0.467 | +0.033 | -0.067 to +0.167 |
| Required tools called | 0.900 | 0.867 | -0.033 | -0.100 to +0.000 |
| Write took effect | 0.533 | 0.500 | -0.033 | -0.133 to +0.067 |
| LLM calls per case | 7.967 | 5.400 | -2.567 | -3.167 to -2.033 |

Success on both: 13. Only A: 2. Only B: 1. Neither: 14.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 15 | 14 |
| wrong action | 15 | 16 |

## Secondary fields when the action was right

- p3-lite-dev30-r2: 15 cases with the right action; approval flag right in 6, urgency right in 10.
- p3-lite-dev30-nosup: 14 cases with the right action; approval flag right in 5, urgency right in 10.

## Expected action against chosen action: p3-lite-dev30-r2

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 4 | 2 | 1 | 0 | 1 |
| request correction | 0 | 4 | 0 | 0 | 2 |
| route to buyer | 0 | 0 | 3 | 0 | 1 |
| raise dispute | 1 | 1 | 2 | 2 | 0 |
| escalate | 1 | 1 | 1 | 1 | 2 |

## Expected action against chosen action: p3-lite-dev30-nosup

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 3 | 3 | 2 | 0 | 0 |
| request correction | 0 | 3 | 2 | 0 | 1 |
| route to buyer | 0 | 0 | 4 | 0 | 0 |
| raise dispute | 1 | 1 | 2 | 2 | 0 |
| escalate | 1 | 1 | 1 | 1 | 2 |

## Every case

| Case | Type | Expected | p3-lite-dev30-r2 | p3-lite-dev30-nosup |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0043 | wrong_supplier_details | escalate | FAIL raise_dispute (wrong action) | FAIL raise_dispute (wrong action) |
| C-0052 | missing_po | approve | OK approve (success) | OK approve (success) |
| C-0063 | price_mismatch | approve | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0075 | price_mismatch | approve | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0096 | partial_delivery | approve | OK approve (success) | OK approve (success) |
| C-0113 | missing_po | approve | OK approve (success) | OK approve (success) |
| C-0115 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0122 | quantity_mismatch | correct | FAIL escalate (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | OK escalate (success) |
| C-0139 | wrong_supplier_details | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0155 | quantity_mismatch | correct | OK correct (success) | FAIL route_to_buyer (wrong action) |
| C-0175 | partial_delivery | approve | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0178 | missing_po | correct | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0182 | duplicate_invoice | escalate | FAIL approve (wrong action) | FAIL approve (wrong action) |
| C-0185 | quantity_mismatch | escalate | OK escalate (success) | OK escalate (success) |
| C-0188 | missing_po | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0214 | duplicate_invoice | raise_dispute | FAIL approve (wrong action) | FAIL approve (wrong action) |
| C-0226 | price_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0250 | quantity_mismatch | approve | FAIL escalate (wrong action) | FAIL correct (wrong action) |
| C-0253 | quantity_mismatch | route_to_buyer | FAIL escalate (wrong action) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

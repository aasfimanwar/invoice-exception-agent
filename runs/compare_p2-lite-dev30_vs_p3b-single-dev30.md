# p2-lite-dev30 (A) against p3b-single-dev30 (B)

30 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.267 | 0.233 | -0.033 | -0.233 to +0.167 |
| Action correct | 0.567 | 0.533 | -0.033 | -0.233 to +0.167 |
| Primary type correct | 0.833 | 0.833 | +0.000 | -0.100 to +0.100 |
| Urgency correct | 0.733 | 1.000 | +0.267 | +0.100 to +0.433 |
| Human-approval flag correct | 0.733 | 0.733 | +0.000 | -0.233 to +0.200 |
| Urgency correct, model's own value | 0.733 | 0.700 | -0.033 | -0.167 to +0.100 |
| Human-approval flag correct, model's own value | 0.733 | 0.567 | -0.167 | -0.367 to +0.000 |
| Required tools called | 0.667 | 0.367 | -0.300 | -0.533 to -0.033 |
| Write took effect | 0.333 | 0.333 | +0.000 | -0.200 to +0.200 |
| LLM calls per case | 3.400 | 3.533 | +0.133 | -0.167 to +0.467 |

Success on both: 2. Only A: 6. Only B: 5. Neither: 17.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 8 | 7 |
| right action, write did not take effect | 9 | 9 |
| wrong action | 13 | 14 |

## Secondary fields when the action was right

- p2-lite-dev30: 17 cases with the right action; approval flag right in 12, urgency right in 11.
- p3b-single-dev30: 16 cases with the right action; approval flag right in 16, urgency right in 16.

## Expected action against chosen action: p2-lite-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 1 | 4 | 1 | 0 | 2 |
| request correction | 0 | 5 | 0 | 0 | 1 |
| route to buyer | 0 | 1 | 3 | 0 | 0 |
| raise dispute | 0 | 0 | 2 | 4 | 0 |
| escalate | 0 | 0 | 2 | 0 | 4 |

## Expected action against chosen action: p3b-single-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 5 | 1 | 0 | 0 | 2 |
| request correction | 0 | 3 | 2 | 0 | 1 |
| route to buyer | 0 | 1 | 2 | 0 | 1 |
| raise dispute | 0 | 0 | 2 | 4 | 0 |
| escalate | 1 | 1 | 1 | 1 | 2 |

## Every case

| Case | Type | Expected | p2-lite-dev30 | p3b-single-dev30 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL raise_dispute (right action, write did not take effect) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | FAIL route_to_buyer (wrong action) | FAIL correct (wrong action) |
| C-0043 | wrong_supplier_details | escalate | OK escalate (success) | OK escalate (success) |
| C-0052 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0063 | price_mismatch | approve | FAIL correct (wrong action) | FAIL approve (right action, write did not take effect) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | FAIL correct (right action, write did not take effect) |
| C-0075 | price_mismatch | approve | FAIL correct (wrong action) | FAIL approve (right action, write did not take effect) |
| C-0096 | partial_delivery | approve | FAIL approve (right action, write did not take effect) | OK approve (success) |
| C-0113 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL raise_dispute (right action, write did not take effect) |
| C-0122 | quantity_mismatch | correct | OK correct (success) | FAIL route_to_buyer (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | OK escalate (success) |
| C-0139 | wrong_supplier_details | route_to_buyer | FAIL route_to_buyer (right action, write did not take effect) | OK route_to_buyer (success) |
| C-0155 | quantity_mismatch | correct | OK correct (success) | FAIL route_to_buyer (wrong action) |
| C-0175 | partial_delivery | approve | FAIL correct (wrong action) | FAIL approve (right action, write did not take effect) |
| C-0178 | missing_po | correct | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0182 | duplicate_invoice | escalate | OK escalate (success) | FAIL approve (wrong action) |
| C-0185 | quantity_mismatch | escalate | OK escalate (success) | FAIL raise_dispute (wrong action) |
| C-0188 | missing_po | route_to_buyer | FAIL route_to_buyer (right action, write did not take effect) | FAIL escalate (wrong action) |
| C-0214 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL raise_dispute (right action, write did not take effect) |
| C-0226 | price_mismatch | correct | OK correct (success) | FAIL correct (right action, write did not take effect) |
| C-0232 | price_mismatch | escalate | FAIL route_to_buyer (wrong action) | FAIL correct (wrong action) |
| C-0250 | quantity_mismatch | approve | FAIL correct (wrong action) | OK approve (success) |
| C-0253 | quantity_mismatch | route_to_buyer | FAIL route_to_buyer (right action, write did not take effect) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL raise_dispute (right action, write did not take effect) |
| C-0274 | wrong_supplier_details | correct | FAIL correct (right action, write did not take effect) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

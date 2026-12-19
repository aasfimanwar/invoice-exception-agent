# p3b-single-dev30 (A) against p3b-multi-nosup-dev30-r2 (B)

30 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.233 | 0.467 | +0.233 | +0.067 to +0.433 |
| Action correct | 0.533 | 0.467 | -0.067 | -0.267 to +0.100 |
| Primary type correct | 0.833 | 0.767 | -0.067 | -0.233 to +0.067 |
| Urgency correct | 1.000 | 1.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.733 | 0.800 | +0.067 | -0.067 to +0.200 |
| Urgency correct, model's own value | 0.700 | 0.633 | -0.067 | -0.233 to +0.100 |
| Human-approval flag correct, model's own value | 0.567 | 0.433 | -0.133 | -0.301 to +0.033 |
| Required tools called | 0.367 | 0.367 | +0.000 | -0.133 to +0.133 |
| Required evidence gathered | 0.833 | 0.833 | +0.000 | -0.133 to +0.133 |
| Write took effect | 0.333 | 0.500 | +0.167 | -0.033 to +0.367 |
| LLM calls per case | 3.533 | 5.433 | +1.900 | +1.600 to +2.200 |

Success on both: 6. Only A: 1. Only B: 8. Neither: 15.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 7 | 14 |
| right action, write did not take effect | 9 | 0 |
| wrong action | 14 | 16 |

## Secondary fields when the action was right

- p3b-single-dev30: 16 cases with the right action; approval flag right in 16, urgency right in 16.
- p3b-multi-nosup-dev30-r2: 14 cases with the right action; approval flag right in 14, urgency right in 14.

## Expected action against chosen action: p3b-single-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 5 | 1 | 0 | 0 | 2 |
| request correction | 0 | 3 | 2 | 0 | 1 |
| route to buyer | 0 | 1 | 2 | 0 | 1 |
| raise dispute | 0 | 0 | 2 | 4 | 0 |
| escalate | 1 | 1 | 1 | 1 | 2 |

## Expected action against chosen action: p3b-multi-nosup-dev30-r2

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 5 | 1 | 0 | 0 | 2 |
| request correction | 0 | 4 | 2 | 0 | 0 |
| route to buyer | 0 | 1 | 3 | 0 | 0 |
| raise dispute | 2 | 0 | 2 | 1 | 1 |
| escalate | 1 | 1 | 2 | 1 | 1 |

## Every case

| Case | Type | Expected | p3b-single-dev30 | p3b-multi-nosup-dev30-r2 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL approve (wrong action) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | FAIL correct (wrong action) | FAIL escalate (wrong action) |
| C-0043 | wrong_supplier_details | escalate | OK escalate (success) | OK escalate (success) |
| C-0052 | missing_po | approve | FAIL escalate (wrong action) | OK approve (success) |
| C-0063 | price_mismatch | approve | FAIL approve (right action, write did not take effect) | OK approve (success) |
| C-0064 | duplicate_invoice | correct | FAIL correct (right action, write did not take effect) | OK correct (success) |
| C-0075 | price_mismatch | approve | FAIL approve (right action, write did not take effect) | OK approve (success) |
| C-0096 | partial_delivery | approve | OK approve (success) | OK approve (success) |
| C-0113 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | OK raise_dispute (success) |
| C-0122 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | FAIL raise_dispute (wrong action) |
| C-0139 | wrong_supplier_details | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0155 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | OK correct (success) |
| C-0175 | partial_delivery | approve | FAIL approve (right action, write did not take effect) | FAIL correct (wrong action) |
| C-0178 | missing_po | correct | FAIL escalate (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0182 | duplicate_invoice | escalate | FAIL approve (wrong action) | FAIL approve (wrong action) |
| C-0185 | quantity_mismatch | escalate | FAIL raise_dispute (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0188 | missing_po | route_to_buyer | FAIL escalate (wrong action) | OK route_to_buyer (success) |
| C-0214 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL approve (wrong action) |
| C-0226 | price_mismatch | correct | FAIL correct (right action, write did not take effect) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0250 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0253 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL escalate (wrong action) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

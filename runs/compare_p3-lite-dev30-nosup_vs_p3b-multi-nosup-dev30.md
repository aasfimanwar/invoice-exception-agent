# p3-lite-dev30-nosup (A) against p3b-multi-nosup-dev30 (B)

28 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.500 | 0.500 | +0.000 | -0.214 to +0.214 |
| Action correct | 0.500 | 0.536 | +0.036 | -0.214 to +0.250 |
| Primary type correct | 0.786 | 0.786 | +0.000 | +0.000 to +0.000 |
| Urgency correct | 0.643 | 0.893 | +0.250 | +0.036 to +0.464 |
| Human-approval flag correct | 0.429 | 0.786 | +0.357 | +0.071 to +0.607 |
| Urgency correct, model's own value | 0.643 | 0.571 | -0.071 | -0.179 to +0.000 |
| Human-approval flag correct, model's own value | 0.429 | 0.393 | -0.036 | -0.250 to +0.143 |
| Required tools called | 0.857 | 0.393 | -0.464 | -0.679 to -0.250 |
| Write took effect | 0.536 | 0.536 | +0.000 | -0.214 to +0.214 |
| LLM calls per case | 5.429 | 5.429 | +0.000 | -0.286 to +0.286 |

Success on both: 9. Only A: 5. Only B: 5. Neither: 9.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 14 | 14 |
| forced (protocol_error) | 0 | 3 |
| wrong action | 14 | 11 |

## Secondary fields when the action was right

- p3-lite-dev30-nosup: 14 cases with the right action; approval flag right in 5, urgency right in 10.
- p3b-multi-nosup-dev30: 15 cases with the right action; approval flag right in 14, urgency right in 14.

## Expected action against chosen action: p3-lite-dev30-nosup

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 3 | 3 | 2 | 0 | 0 |
| request correction | 0 | 3 | 2 | 0 | 1 |
| route to buyer | 0 | 0 | 4 | 0 | 0 |
| raise dispute | 1 | 1 | 0 | 2 | 0 |
| escalate | 1 | 1 | 1 | 1 | 2 |

## Expected action against chosen action: p3b-multi-nosup-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 5 | 1 | 0 | 0 | 2 |
| request correction | 0 | 4 | 2 | 0 | 0 |
| route to buyer | 0 | 1 | 3 | 0 | 0 |
| raise dispute | 0 | 0 | 0 | 1 | 3 |
| escalate | 0 | 1 | 2 | 1 | 2 |

## Every case

| Case | Type | Expected | p3-lite-dev30-nosup | p3b-multi-nosup-dev30 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL correct (wrong action) | FAIL escalate (forced (protocol_error)) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0043 | wrong_supplier_details | escalate | FAIL raise_dispute (wrong action) | OK escalate (success) |
| C-0052 | missing_po | approve | OK approve (success) | OK approve (success) |
| C-0063 | price_mismatch | approve | FAIL correct (wrong action) | OK approve (success) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0075 | price_mismatch | approve | FAIL correct (wrong action) | OK approve (success) |
| C-0096 | partial_delivery | approve | OK approve (success) | OK approve (success) |
| C-0113 | missing_po | approve | OK approve (success) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0122 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | FAIL raise_dispute (wrong action) |
| C-0139 | wrong_supplier_details | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0155 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | OK correct (success) |
| C-0175 | partial_delivery | approve | FAIL route_to_buyer (wrong action) | FAIL correct (wrong action) |
| C-0178 | missing_po | correct | FAIL escalate (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0182 | duplicate_invoice | escalate | FAIL approve (wrong action) | FAIL escalate (forced (protocol_error)) |
| C-0185 | quantity_mismatch | escalate | OK escalate (success) | FAIL route_to_buyer (wrong action) |
| C-0188 | missing_po | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0214 | duplicate_invoice | raise_dispute | FAIL approve (wrong action) | FAIL escalate (forced (protocol_error)) |
| C-0226 | price_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0250 | quantity_mismatch | approve | FAIL correct (wrong action) | OK approve (success) |
| C-0253 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | OK raise_dispute (success) | FAIL escalate (wrong action) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | OK route_to_buyer (success) | FAIL correct (wrong action) |

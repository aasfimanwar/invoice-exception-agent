# p3c-single-hand (A) against p3c-multi-nosup-hand (B)

60 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.467 | 0.517 | +0.050 | -0.083 to +0.183 |
| Action correct | 0.467 | 0.517 | +0.050 | -0.083 to +0.183 |
| Primary type correct | 0.733 | 0.867 | +0.133 | +0.033 to +0.233 |
| Urgency correct | 1.000 | 1.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.717 | 0.700 | -0.017 | -0.133 to +0.083 |
| Urgency correct, model's own value | 0.633 | 0.750 | +0.117 | +0.017 to +0.233 |
| Human-approval flag correct, model's own value | 0.467 | 0.550 | +0.083 | -0.017 to +0.183 |
| Required tools called | 0.283 | 0.400 | +0.117 | -0.017 to +0.250 |
| Required evidence gathered | 0.783 | 0.867 | +0.083 | -0.033 to +0.217 |
| Write took effect | 0.517 | 0.550 | +0.033 | -0.100 to +0.183 |
| LLM calls per case | 3.217 | 5.750 | +2.533 | +2.333 to +2.717 |

Success on both: 21. Only A: 7. Only B: 10. Neither: 22.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 28 | 31 |
| wrong action | 32 | 29 |

## Secondary fields when the action was right

- p3c-single-hand: 28 cases with the right action; approval flag right in 28, urgency right in 28.
- p3c-multi-nosup-hand: 31 cases with the right action; approval flag right in 31, urgency right in 31.

## Expected action against chosen action: p3c-single-hand

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 10 | 0 | 1 | 0 | 2 |
| request correction | 2 | 5 | 5 | 3 | 2 |
| route to buyer | 0 | 1 | 7 | 0 | 0 |
| raise dispute | 0 | 1 | 3 | 5 | 0 |
| escalate | 3 | 3 | 3 | 3 | 1 |

## Expected action against chosen action: p3c-multi-nosup-hand

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 8 | 0 | 3 | 0 | 2 |
| request correction | 0 | 9 | 6 | 1 | 1 |
| route to buyer | 0 | 1 | 4 | 0 | 3 |
| raise dispute | 0 | 1 | 3 | 5 | 0 |
| escalate | 2 | 2 | 4 | 0 | 5 |

## Every case

| Case | Type | Expected | p3c-single-hand | p3c-multi-nosup-hand |
|---|---|---|---|---|
| C-0008 | partial_delivery | escalate | FAIL correct (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0011 | wrong_supplier_details | correct | FAIL approve (wrong action) | OK correct (success) |
| C-0015 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0027 | wrong_supplier_details | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0028 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0036 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0037 | price_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0042 | duplicate_invoice | approve | OK approve (success) | OK approve (success) |
| C-0043 | wrong_supplier_details | escalate | FAIL approve (wrong action) | OK escalate (success) |
| C-0052 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0057 | missing_po | correct | FAIL escalate (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0063 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0070 | wrong_supplier_details | correct | FAIL raise_dispute (wrong action) | OK correct (success) |
| C-0072 | duplicate_invoice | correct | FAIL raise_dispute (wrong action) | FAIL raise_dispute (wrong action) |
| C-0075 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0087 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0096 | partial_delivery | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0113 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0116 | partial_delivery | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0122 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0124 | price_mismatch | raise_dispute | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | OK escalate (success) |
| C-0137 | duplicate_invoice | escalate | FAIL raise_dispute (wrong action) | FAIL approve (wrong action) |
| C-0139 | wrong_supplier_details | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0141 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0154 | quantity_mismatch | approve | FAIL route_to_buyer (wrong action) | OK approve (success) |
| C-0155 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | OK correct (success) |
| C-0156 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0158 | wrong_supplier_details | escalate | FAIL raise_dispute (wrong action) | OK escalate (success) |
| C-0171 | quantity_mismatch | correct | OK correct (success) | FAIL route_to_buyer (wrong action) |
| C-0175 | partial_delivery | approve | OK approve (success) | FAIL route_to_buyer (wrong action) |
| C-0178 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0179 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0182 | duplicate_invoice | escalate | FAIL raise_dispute (wrong action) | FAIL approve (wrong action) |
| C-0184 | partial_delivery | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0185 | quantity_mismatch | escalate | FAIL route_to_buyer (wrong action) | OK escalate (success) |
| C-0188 | missing_po | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0193 | missing_po | correct | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0197 | wrong_supplier_details | escalate | FAIL approve (wrong action) | OK escalate (success) |
| C-0214 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0216 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0220 | partial_delivery | escalate | FAIL approve (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0226 | price_mismatch | correct | FAIL approve (wrong action) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0235 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0242 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0250 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0251 | missing_po | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0253 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0270 | wrong_supplier_details | correct | FAIL raise_dispute (wrong action) | OK correct (success) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0280 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0284 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

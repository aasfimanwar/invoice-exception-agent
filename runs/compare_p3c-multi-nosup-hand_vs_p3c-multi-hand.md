# p3c-multi-nosup-hand (A) against p3c-multi-hand (B)

60 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.517 | 0.533 | +0.017 | -0.050 to +0.083 |
| Action correct | 0.517 | 0.533 | +0.017 | -0.050 to +0.083 |
| Primary type correct | 0.867 | 0.867 | +0.000 | +0.000 to +0.000 |
| Urgency correct | 1.000 | 1.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.700 | 0.667 | -0.033 | -0.133 to +0.067 |
| Urgency correct, model's own value | 0.750 | 0.750 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct, model's own value | 0.550 | 0.533 | -0.017 | -0.083 to +0.033 |
| Required tools called | 0.400 | 0.417 | +0.017 | +0.000 to +0.050 |
| Required evidence gathered | 0.867 | 0.883 | +0.017 | +0.000 to +0.050 |
| Write took effect | 0.550 | 0.567 | +0.017 | -0.050 to +0.083 |
| LLM calls per case | 5.750 | 7.900 | +2.150 | +1.833 to +2.500 |

Success on both: 29. Only A: 2. Only B: 3. Neither: 26.

## Why cases failed

| Reason | A | B |
|---|---|---|
| success | 31 | 32 |
| wrong action | 29 | 28 |

## Secondary fields when the action was right

- p3c-multi-nosup-hand: 31 cases with the right action; approval flag right in 31, urgency right in 31.
- p3c-multi-hand: 32 cases with the right action; approval flag right in 32, urgency right in 32.

## Expected action against chosen action: p3c-multi-nosup-hand

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 8 | 0 | 3 | 0 | 2 |
| request correction | 0 | 9 | 6 | 1 | 1 |
| route to buyer | 0 | 1 | 4 | 0 | 3 |
| raise dispute | 0 | 1 | 3 | 5 | 0 |
| escalate | 2 | 2 | 4 | 0 | 5 |

## Expected action against chosen action: p3c-multi-hand

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| approve within tolerance | 8 | 1 | 1 | 0 | 3 |
| request correction | 0 | 9 | 2 | 1 | 5 |
| route to buyer | 0 | 1 | 3 | 0 | 4 |
| raise dispute | 0 | 1 | 2 | 5 | 1 |
| escalate | 2 | 2 | 2 | 0 | 7 |

## Every case

| Case | Type | Expected | p3c-multi-nosup-hand | p3c-multi-hand |
|---|---|---|---|---|
| C-0008 | partial_delivery | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0011 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0015 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0025 | missing_po | escalate | FAIL route_to_buyer (wrong action) | OK escalate (success) |
| C-0027 | wrong_supplier_details | approve | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0028 | missing_po | escalate | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0036 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0037 | price_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0042 | duplicate_invoice | approve | OK approve (success) | OK approve (success) |
| C-0043 | wrong_supplier_details | escalate | OK escalate (success) | OK escalate (success) |
| C-0052 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0057 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0063 | price_mismatch | approve | OK approve (success) | FAIL correct (wrong action) |
| C-0064 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0070 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0072 | duplicate_invoice | correct | FAIL raise_dispute (wrong action) | FAIL raise_dispute (wrong action) |
| C-0075 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0087 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0096 | partial_delivery | approve | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0113 | missing_po | approve | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0115 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0116 | partial_delivery | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0122 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0124 | price_mismatch | raise_dispute | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0132 | partial_delivery | escalate | OK escalate (success) | OK escalate (success) |
| C-0137 | duplicate_invoice | escalate | FAIL approve (wrong action) | FAIL approve (wrong action) |
| C-0139 | wrong_supplier_details | route_to_buyer | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0141 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0154 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0155 | quantity_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0156 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0158 | wrong_supplier_details | escalate | OK escalate (success) | OK escalate (success) |
| C-0171 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0175 | partial_delivery | approve | FAIL route_to_buyer (wrong action) | OK approve (success) |
| C-0178 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0179 | duplicate_invoice | correct | OK correct (success) | OK correct (success) |
| C-0182 | duplicate_invoice | escalate | FAIL approve (wrong action) | FAIL approve (wrong action) |
| C-0184 | partial_delivery | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0185 | quantity_mismatch | escalate | OK escalate (success) | OK escalate (success) |
| C-0188 | missing_po | route_to_buyer | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0193 | missing_po | correct | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0197 | wrong_supplier_details | escalate | OK escalate (success) | OK escalate (success) |
| C-0214 | duplicate_invoice | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0216 | quantity_mismatch | correct | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0220 | partial_delivery | escalate | FAIL route_to_buyer (wrong action) | OK escalate (success) |
| C-0226 | price_mismatch | correct | OK correct (success) | OK correct (success) |
| C-0232 | price_mismatch | escalate | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0235 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0242 | price_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0250 | quantity_mismatch | approve | OK approve (success) | OK approve (success) |
| C-0251 | missing_po | route_to_buyer | FAIL escalate (wrong action) | FAIL escalate (wrong action) |
| C-0253 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | OK route_to_buyer (success) |
| C-0264 | wrong_supplier_details | raise_dispute | OK raise_dispute (success) | OK raise_dispute (success) |
| C-0270 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0274 | wrong_supplier_details | correct | OK correct (success) | OK correct (success) |
| C-0279 | price_mismatch | route_to_buyer | FAIL correct (wrong action) | FAIL correct (wrong action) |
| C-0280 | quantity_mismatch | route_to_buyer | OK route_to_buyer (success) | FAIL escalate (wrong action) |
| C-0283 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |
| C-0284 | missing_po | correct | FAIL route_to_buyer (wrong action) | FAIL escalate (wrong action) |
| C-0286 | partial_delivery | raise_dispute | FAIL route_to_buyer (wrong action) | FAIL route_to_buyer (wrong action) |

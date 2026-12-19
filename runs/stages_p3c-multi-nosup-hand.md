# Stage report: p3c-multi-nosup-hand

60 cases. Each stage is read from the saved transcript. This run has no triage stage.

| Stage | Result |
|---|---|
| Investigator reported the true type, overall | 52 of 60 |
| Resolver chose the right action, overall | 31 of 60 |
| Resolver right, when the investigator reported the true type | 25 of 52 |
| Resolver right, when the investigator reported another type | 6 of 8 |
| Cases stopped by a guard | 0 |

## Every case

| Case | True type | Triage suspected | Investigator reported | Expected | Chosen | Supervisor |
|---|---|---|---|---|---|---|
| C-0008 | partial_delivery | - | partial_delivery | escalate | route_to_buyer (WRONG) | - |
| C-0011 | wrong_supplier_details | - | wrong_supplier_details | request_correction | request_correction (ok) | - |
| C-0015 | duplicate_invoice | - | duplicate_invoice | raise_dispute | raise_dispute (ok) | - |
| C-0025 | missing_po | - | missing_po | escalate | route_to_buyer (WRONG) | - |
| C-0027 | wrong_supplier_details | - | wrong_supplier_details | approve_within_tolerance | route_to_buyer (WRONG) | - |
| C-0028 | missing_po | - | missing_po | escalate | route_to_buyer (WRONG) | - |
| C-0036 | price_mismatch | - | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0037 | price_mismatch | - | price_mismatch | request_correction | request_correction (ok) | - |
| C-0042 | duplicate_invoice | - | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0043 | wrong_supplier_details | - | wrong_supplier_details | escalate | escalate (ok) | - |
| C-0052 | missing_po | - | missing_po | approve_within_tolerance | escalate (WRONG) | - |
| C-0057 | missing_po | - | missing_po | request_correction | route_to_buyer (WRONG) | - |
| C-0063 | price_mismatch | - | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0064 | duplicate_invoice | - | price_mismatch | request_correction | request_correction (ok) | - |
| C-0070 | wrong_supplier_details | - | wrong_supplier_details | request_correction | request_correction (ok) | - |
| C-0072 | duplicate_invoice | - | duplicate_invoice | request_correction | raise_dispute (WRONG) | - |
| C-0075 | price_mismatch | - | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0087 | quantity_mismatch | - | quantity_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0096 | partial_delivery | - | partial_delivery | approve_within_tolerance | route_to_buyer (WRONG) | - |
| C-0113 | missing_po | - | missing_po | approve_within_tolerance | escalate (WRONG) | - |
| C-0115 | duplicate_invoice | - | duplicate_invoice | raise_dispute | raise_dispute (ok) | - |
| C-0116 | partial_delivery | - | partial_delivery | route_to_buyer | route_to_buyer (ok) | - |
| C-0122 | quantity_mismatch | - | quantity_mismatch | request_correction | route_to_buyer (WRONG) | - |
| C-0124 | price_mismatch | - | price_mismatch | raise_dispute | request_correction (WRONG) | - |
| C-0132 | partial_delivery | - | missing_po | escalate | escalate (ok) | - |
| C-0137 | duplicate_invoice | - | wrong_supplier_details | escalate | approve_within_tolerance (WRONG) | - |
| C-0139 | wrong_supplier_details | - | wrong_supplier_details | route_to_buyer | escalate (WRONG) | - |
| C-0141 | duplicate_invoice | - | duplicate_invoice | raise_dispute | raise_dispute (ok) | - |
| C-0154 | quantity_mismatch | - | quantity_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0155 | quantity_mismatch | - | quantity_mismatch | request_correction | request_correction (ok) | - |
| C-0156 | price_mismatch | - | price_mismatch | escalate | request_correction (WRONG) | - |
| C-0158 | wrong_supplier_details | - | wrong_supplier_details | escalate | escalate (ok) | - |
| C-0171 | quantity_mismatch | - | quantity_mismatch | request_correction | route_to_buyer (WRONG) | - |
| C-0175 | partial_delivery | - | partial_delivery | approve_within_tolerance | route_to_buyer (WRONG) | - |
| C-0178 | missing_po | - | missing_po | request_correction | route_to_buyer (WRONG) | - |
| C-0179 | duplicate_invoice | - | price_mismatch | request_correction | request_correction (ok) | - |
| C-0182 | duplicate_invoice | - | price_mismatch | escalate | approve_within_tolerance (WRONG) | - |
| C-0184 | partial_delivery | - | partial_delivery | route_to_buyer | route_to_buyer (ok) | - |
| C-0185 | quantity_mismatch | - | missing_po | escalate | escalate (ok) | - |
| C-0188 | missing_po | - | missing_po | route_to_buyer | escalate (WRONG) | - |
| C-0193 | missing_po | - | missing_po | request_correction | escalate (WRONG) | - |
| C-0197 | wrong_supplier_details | - | wrong_supplier_details | escalate | escalate (ok) | - |
| C-0214 | duplicate_invoice | - | duplicate_invoice | raise_dispute | raise_dispute (ok) | - |
| C-0216 | quantity_mismatch | - | quantity_mismatch | request_correction | route_to_buyer (WRONG) | - |
| C-0220 | partial_delivery | - | partial_delivery | escalate | route_to_buyer (WRONG) | - |
| C-0226 | price_mismatch | - | price_mismatch | request_correction | request_correction (ok) | - |
| C-0232 | price_mismatch | - | price_mismatch | escalate | request_correction (WRONG) | - |
| C-0235 | partial_delivery | - | partial_delivery | raise_dispute | route_to_buyer (WRONG) | - |
| C-0242 | price_mismatch | - | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0250 | quantity_mismatch | - | quantity_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0251 | missing_po | - | missing_po | route_to_buyer | escalate (WRONG) | - |
| C-0253 | quantity_mismatch | - | partial_delivery | route_to_buyer | route_to_buyer (ok) | - |
| C-0264 | wrong_supplier_details | - | wrong_supplier_details | raise_dispute | raise_dispute (ok) | - |
| C-0270 | wrong_supplier_details | - | wrong_supplier_details | request_correction | request_correction (ok) | - |
| C-0274 | wrong_supplier_details | - | wrong_supplier_details | request_correction | request_correction (ok) | - |
| C-0279 | price_mismatch | - | price_mismatch | route_to_buyer | request_correction (WRONG) | - |
| C-0280 | quantity_mismatch | - | quantity_mismatch | route_to_buyer | route_to_buyer (ok) | - |
| C-0283 | partial_delivery | - | partial_delivery | raise_dispute | route_to_buyer (WRONG) | - |
| C-0284 | missing_po | - | missing_po | request_correction | route_to_buyer (WRONG) | - |
| C-0286 | partial_delivery | - | partial_delivery | raise_dispute | route_to_buyer (WRONG) | - |

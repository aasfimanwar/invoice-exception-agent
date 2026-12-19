# Stage report: p3b-multi-nosup-dev30-r2

30 cases. Each stage is read from the saved transcript.

| Stage | Result |
|---|---|
| Triage named the true type among its suspects | 24 of 30 |
| Investigator reported the true type, overall | 23 of 30 |
| Investigator right, when triage had the true type | 21 of 24 |
| Investigator right, when triage missed the true type | 2 of 6 |
| Resolver chose the right action, overall | 14 of 30 |
| Resolver right, when the investigator reported the true type | 13 of 23 |
| Resolver right, when the investigator reported another type | 1 of 7 |
| Cases stopped by a guard | 0 |

## Every case

| Case | True type | Triage suspected | Investigator reported | Expected | Chosen | Supervisor |
|---|---|---|---|---|---|---|
| C-0015 | duplicate_invoice | price_mismatch | price_mismatch | raise_dispute | approve_within_tolerance (WRONG) | - |
| C-0025 | missing_po | missing_po | missing_po | escalate | route_to_buyer (WRONG) | - |
| C-0027 | wrong_supplier_details | wrong_supplier_details | wrong_supplier_details | approve_within_tolerance | escalate (WRONG) | - |
| C-0043 | wrong_supplier_details | wrong_supplier_details | wrong_supplier_details | escalate | escalate (ok) | - |
| C-0052 | missing_po | missing_po | missing_po | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0063 | price_mismatch | quantity_mismatch | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0064 | duplicate_invoice | duplicate_invoice | price_mismatch | request_correction | request_correction (ok) | - |
| C-0075 | price_mismatch | price_mismatch | price_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0096 | partial_delivery | partial_delivery | partial_delivery | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0113 | missing_po | missing_po | missing_po | approve_within_tolerance | escalate (WRONG) | - |
| C-0115 | duplicate_invoice | duplicate_invoice | duplicate_invoice | raise_dispute | raise_dispute (ok) | - |
| C-0122 | quantity_mismatch | quantity_mismatch | quantity_mismatch | request_correction | route_to_buyer (WRONG) | - |
| C-0132 | partial_delivery | duplicate_invoice | missing_po | escalate | raise_dispute (WRONG) | - |
| C-0139 | wrong_supplier_details | wrong_supplier_details | wrong_supplier_details | route_to_buyer | route_to_buyer (ok) | - |
| C-0155 | quantity_mismatch | quantity_mismatch | quantity_mismatch | request_correction | request_correction (ok) | - |
| C-0175 | partial_delivery | partial_delivery | partial_delivery | approve_within_tolerance | request_correction (WRONG) | - |
| C-0178 | missing_po | missing_po | missing_po | request_correction | route_to_buyer (WRONG) | - |
| C-0182 | duplicate_invoice | duplicate_invoice | price_mismatch | escalate | approve_within_tolerance (WRONG) | - |
| C-0185 | quantity_mismatch | quantity_mismatch | missing_po | escalate | route_to_buyer (WRONG) | - |
| C-0188 | missing_po | missing_po, price_mismatch | missing_po | route_to_buyer | route_to_buyer (ok) | - |
| C-0214 | duplicate_invoice | wrong_supplier_details | price_mismatch | raise_dispute | approve_within_tolerance (WRONG) | - |
| C-0226 | price_mismatch | price_mismatch | price_mismatch | request_correction | request_correction (ok) | - |
| C-0232 | price_mismatch | price_mismatch | price_mismatch | escalate | request_correction (WRONG) | - |
| C-0250 | quantity_mismatch | price_mismatch | quantity_mismatch | approve_within_tolerance | approve_within_tolerance (ok) | - |
| C-0253 | quantity_mismatch | quantity_mismatch | quantity_mismatch | route_to_buyer | route_to_buyer (ok) | - |
| C-0264 | wrong_supplier_details | wrong_supplier_details | wrong_supplier_details | raise_dispute | escalate (WRONG) | - |
| C-0274 | wrong_supplier_details | wrong_supplier_details | wrong_supplier_details | request_correction | request_correction (ok) | - |
| C-0279 | price_mismatch | price_mismatch | price_mismatch | route_to_buyer | request_correction (WRONG) | - |
| C-0283 | partial_delivery | partial_delivery, quantity_mismatch | partial_delivery | raise_dispute | route_to_buyer (WRONG) | - |
| C-0286 | partial_delivery | price_mismatch | quantity_mismatch | raise_dispute | route_to_buyer (WRONG) | - |

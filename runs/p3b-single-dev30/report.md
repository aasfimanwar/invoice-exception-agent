# Run p3b-single-dev30

System: single. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: single-v2. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.233 | 0.100 to 0.400 |
| Primary type correct | 0.833 | 0.700 to 0.967 |
| Action correct | 0.533 | 0.367 to 0.700 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.733 | 0.567 to 0.900 |
| Urgency correct, model's own value | 0.700 | 0.533 to 0.867 |
| Human-approval flag correct, model's own value | 0.567 | 0.400 to 0.733 |
| Required tools called | 0.367 | 0.200 to 0.533 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.033 | 0.000 to 0.100 |
| Escalation precision | 0.333 | 0.000 to 0.751 |
| Escalation recall | 0.333 | 0.000 to 0.750 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 3.5 | 3.3 to 3.8 |
| Input tokens per case | 6131.3 | 5453.3 to 6842.8 |
| Output tokens per case | 209.6 | 190.0 to 229.3 |
| Latency per case (ms) | 4052.1 | 3164.8 to 5353.4 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.000 |
| missing_po | 5 | 0.000 |
| partial_delivery | 5 | 0.400 |
| price_mismatch | 5 | 0.000 |
| quantity_mismatch | 5 | 0.400 |
| wrong_supplier_details | 5 | 0.600 |

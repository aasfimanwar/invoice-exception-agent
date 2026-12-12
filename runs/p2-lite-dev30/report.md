# Run p2-lite-dev30

System: single. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: single-v1. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.267 | 0.133 to 0.433 |
| Primary type correct | 0.833 | 0.667 to 0.967 |
| Action correct | 0.567 | 0.400 to 0.733 |
| Urgency correct | 0.733 | 0.567 to 0.900 |
| Human-approval flag correct | 0.733 | 0.567 to 0.867 |
| Required tools called | 0.667 | 0.500 to 0.833 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.100 | 0.000 to 0.233 |
| Escalation precision | 0.571 | 0.167 to 1.000 |
| Escalation recall | 0.667 | 0.250 to 1.000 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 3.4 | 3.1 to 3.7 |
| Input tokens per case | 5211.0 | 4591.6 to 5836.9 |
| Output tokens per case | 199.9 | 178.6 to 221.3 |
| Latency per case (ms) | 4159.3 | 2993.2 to 5622.8 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.400 |
| missing_po | 5 | 0.000 |
| partial_delivery | 5 | 0.200 |
| price_mismatch | 5 | 0.200 |
| quantity_mismatch | 5 | 0.600 |
| wrong_supplier_details | 5 | 0.200 |

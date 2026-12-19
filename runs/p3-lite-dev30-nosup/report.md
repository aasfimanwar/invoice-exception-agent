# Run p3-lite-dev30-nosup

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v1. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.467 | 0.267 to 0.633 |
| Primary type correct | 0.800 | 0.666 to 0.933 |
| Action correct | 0.467 | 0.267 to 0.633 |
| Urgency correct | 0.633 | 0.467 to 0.800 |
| Human-approval flag correct | 0.467 | 0.300 to 0.667 |
| Required tools called | 0.867 | 0.733 to 0.967 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.067 | 0.000 to 0.167 |
| Escalation precision | 0.667 | 0.000 to 1.000 |
| Escalation recall | 0.333 | 0.000 to 0.750 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 5.4 | 5.2 to 5.6 |
| Input tokens per case | 6807.0 | 6405.5 to 7236.4 |
| Output tokens per case | 405.7 | 386.5 to 424.9 |
| Latency per case (ms) | 14515.0 | 11192.3 to 18072.1 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.400 |
| missing_po | 5 | 0.600 |
| partial_delivery | 5 | 0.400 |
| price_mismatch | 5 | 0.400 |
| quantity_mismatch | 5 | 0.400 |
| wrong_supplier_details | 5 | 0.600 |

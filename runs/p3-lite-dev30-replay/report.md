# Run p3-lite-dev30-replay

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v1. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.500 | 0.300 to 0.667 |
| Primary type correct | 0.800 | 0.666 to 0.933 |
| Action correct | 0.500 | 0.300 to 0.667 |
| Urgency correct | 0.633 | 0.467 to 0.800 |
| Human-approval flag correct | 0.433 | 0.267 to 0.600 |
| Required tools called | 0.900 | 0.800 to 1.000 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.067 | 0.000 to 0.167 |
| Escalation precision | 0.333 | 0.000 to 0.750 |
| Escalation recall | 0.333 | 0.000 to 0.750 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 8.0 | 7.4 to 8.6 |
| Input tokens per case | 10946.8 | 9789.2 to 12277.1 |
| Output tokens per case | 523.5 | 471.7 to 583.5 |
| Latency per case (ms) | 22116.4 | 16312.9 to 28864.0 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.400 |
| missing_po | 5 | 0.600 |
| partial_delivery | 5 | 0.400 |
| price_mismatch | 5 | 0.400 |
| quantity_mismatch | 5 | 0.400 |
| wrong_supplier_details | 5 | 0.800 |

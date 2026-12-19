# Run p3b-multi-nosup-dev30-r2

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v2. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.467 | 0.300 to 0.633 |
| Primary type correct | 0.767 | 0.600 to 0.900 |
| Action correct | 0.467 | 0.300 to 0.633 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.800 | 0.633 to 0.933 |
| Urgency correct, model's own value | 0.633 | 0.467 to 0.800 |
| Human-approval flag correct, model's own value | 0.433 | 0.267 to 0.600 |
| Required tools called | 0.367 | 0.200 to 0.533 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.833 | 0.700 to 0.967 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.100 | 0.000 to 0.200 |
| Escalation precision | 0.250 | 0.000 to 1.000 |
| Escalation recall | 0.167 | 0.000 to 0.500 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 5.4 | 5.2 to 5.7 |
| Input tokens per case | 7644.0 | 6978.0 to 8362.8 |
| Output tokens per case | 398.4 | 376.8 to 420.5 |
| Latency per case (ms) | 11124.5 | 8493.5 to 13974.1 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.400 |
| missing_po | 5 | 0.400 |
| partial_delivery | 5 | 0.200 |
| price_mismatch | 5 | 0.600 |
| quantity_mismatch | 5 | 0.600 |
| wrong_supplier_details | 5 | 0.600 |

# Run p3c-multi-nosup-dev30

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v3. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.500 | 0.333 to 0.667 |
| Primary type correct | 0.833 | 0.700 to 0.967 |
| Action correct | 0.500 | 0.333 to 0.667 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.700 | 0.533 to 0.867 |
| Urgency correct, model's own value | 0.800 | 0.633 to 0.933 |
| Human-approval flag correct, model's own value | 0.700 | 0.533 to 0.867 |
| Required tools called | 0.400 | 0.233 to 0.567 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.867 | 0.733 to 0.967 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.033 | 0.000 to 0.100 |
| Escalation precision | 0.429 | 0.000 to 0.858 |
| Escalation recall | 0.500 | 0.000 to 1.000 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 5.7 | 5.5 to 6.0 |
| Input tokens per case | 9076.6 | 8473.3 to 9632.1 |
| Output tokens per case | 408.7 | 386.9 to 429.7 |
| Latency per case (ms) | 6068.4 | 5219.0 to 7110.5 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.800 |
| missing_po | 5 | 0.000 |
| partial_delivery | 5 | 0.200 |
| price_mismatch | 5 | 0.600 |
| quantity_mismatch | 5 | 0.800 |
| wrong_supplier_details | 5 | 0.600 |

# Run p3c-multi-dev30

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v3. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.533 | 0.333 to 0.700 |
| Primary type correct | 0.833 | 0.700 to 0.967 |
| Action correct | 0.533 | 0.333 to 0.700 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.667 | 0.467 to 0.833 |
| Urgency correct, model's own value | 0.800 | 0.633 to 0.933 |
| Human-approval flag correct, model's own value | 0.667 | 0.500 to 0.833 |
| Required tools called | 0.400 | 0.233 to 0.567 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.867 | 0.733 to 0.967 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.033 | 0.000 to 0.100 |
| Escalation precision | 0.364 | 0.091 to 0.667 |
| Escalation recall | 0.667 | 0.200 to 1.000 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 8.0 | 7.4 to 8.6 |
| Input tokens per case | 13473.3 | 12054.1 to 15033.9 |
| Output tokens per case | 529.6 | 465.9 to 602.1 |
| Latency per case (ms) | 10060.4 | 8731.0 to 11513.9 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.800 |
| missing_po | 5 | 0.200 |
| partial_delivery | 5 | 0.400 |
| price_mismatch | 5 | 0.400 |
| quantity_mismatch | 5 | 0.800 |
| wrong_supplier_details | 5 | 0.600 |

# Run p3c-single-dev30

System: single. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: single-v3. Split: dev_subset. Cases: 30.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.533 | 0.367 to 0.700 |
| Primary type correct | 0.733 | 0.567 to 0.867 |
| Action correct | 0.533 | 0.367 to 0.700 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.833 | 0.700 to 0.967 |
| Urgency correct, model's own value | 0.667 | 0.500 to 0.833 |
| Human-approval flag correct, model's own value | 0.567 | 0.399 to 0.733 |
| Required tools called | 0.333 | 0.167 to 0.500 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.833 | 0.699 to 0.967 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.067 | 0.000 to 0.167 |
| Escalation precision | 0.333 | 0.000 to 1.000 |
| Escalation recall | 0.167 | 0.000 to 0.500 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 3.3 | 3.1 to 3.5 |
| Input tokens per case | 5969.3 | 5444.5 to 6524.8 |
| Output tokens per case | 231.2 | 214.9 to 248.2 |
| Latency per case (ms) | 4329.5 | 3715.1 to 4974.9 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 5 | 0.800 |
| missing_po | 5 | 0.200 |
| partial_delivery | 5 | 0.600 |
| price_mismatch | 5 | 0.400 |
| quantity_mismatch | 5 | 0.400 |
| wrong_supplier_details | 5 | 0.800 |

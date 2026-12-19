# Run p3c-single-hand

System: single. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: single-v3. Split: hand. Cases: 60.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.467 | 0.333 to 0.583 |
| Primary type correct | 0.733 | 0.633 to 0.833 |
| Action correct | 0.467 | 0.333 to 0.583 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.717 | 0.600 to 0.817 |
| Urgency correct, model's own value | 0.633 | 0.500 to 0.750 |
| Human-approval flag correct, model's own value | 0.467 | 0.333 to 0.583 |
| Required tools called | 0.283 | 0.167 to 0.400 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.783 | 0.683 to 0.883 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.083 | 0.017 to 0.150 |
| Escalation precision | 0.200 | 0.000 to 0.667 |
| Escalation recall | 0.077 | 0.000 to 0.250 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 3.2 | 3.1 to 3.4 |
| Input tokens per case | 5812.7 | 5459.0 to 6174.3 |
| Output tokens per case | 227.7 | 217.6 to 238.3 |
| Latency per case (ms) | 5235.4 | 4656.5 to 5859.0 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 10 | 0.700 |
| missing_po | 10 | 0.200 |
| partial_delivery | 10 | 0.500 |
| price_mismatch | 10 | 0.500 |
| quantity_mismatch | 10 | 0.500 |
| wrong_supplier_details | 10 | 0.400 |

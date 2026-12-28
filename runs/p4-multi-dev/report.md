# Run p4-multi-dev

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v3. Split: dev. Cases: 205.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.566 | 0.498 to 0.634 |
| Primary type correct | 0.790 | 0.732 to 0.844 |
| Action correct | 0.566 | 0.498 to 0.634 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.678 | 0.615 to 0.741 |
| Urgency correct, model's own value | 0.707 | 0.639 to 0.771 |
| Human-approval flag correct, model's own value | 0.527 | 0.459 to 0.595 |
| Required tools called | 0.385 | 0.317 to 0.454 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.883 | 0.839 to 0.927 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.049 | 0.020 to 0.078 |
| Escalation precision | 0.576 | 0.400 to 0.750 |
| Escalation recall | 0.413 | 0.273 to 0.556 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 5.8 | 5.7 to 5.8 |
| Input tokens per case | 9307.4 | 9085.2 to 9526.5 |
| Output tokens per case | 408.5 | 400.2 to 417.2 |
| Latency per case (ms) | 6858.1 | 6018.5 to 7858.1 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 34 | 0.647 |
| missing_po | 31 | 0.258 |
| partial_delivery | 34 | 0.294 |
| price_mismatch | 42 | 0.595 |
| quantity_mismatch | 30 | 0.767 |
| wrong_supplier_details | 34 | 0.824 |

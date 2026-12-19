# Run p3c-multi-nosup-hand

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v3. Split: hand. Cases: 60.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.517 | 0.383 to 0.634 |
| Primary type correct | 0.867 | 0.767 to 0.950 |
| Action correct | 0.517 | 0.383 to 0.634 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.700 | 0.583 to 0.817 |
| Urgency correct, model's own value | 0.750 | 0.633 to 0.850 |
| Human-approval flag correct, model's own value | 0.550 | 0.433 to 0.667 |
| Required tools called | 0.400 | 0.283 to 0.533 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.867 | 0.783 to 0.950 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.033 | 0.000 to 0.083 |
| Escalation precision | 0.455 | 0.142 to 0.778 |
| Escalation recall | 0.385 | 0.111 to 0.667 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 5.8 | 5.6 to 5.9 |
| Input tokens per case | 9202.9 | 8787.8 to 9587.5 |
| Output tokens per case | 408.9 | 394.1 to 423.4 |
| Latency per case (ms) | 7381.5 | 6206.6 to 8761.8 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 10 | 0.700 |
| missing_po | 10 | 0.000 |
| partial_delivery | 10 | 0.300 |
| price_mismatch | 10 | 0.600 |
| quantity_mismatch | 10 | 0.700 |
| wrong_supplier_details | 10 | 0.800 |

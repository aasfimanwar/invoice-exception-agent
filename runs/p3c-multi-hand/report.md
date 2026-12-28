# Run p3c-multi-hand

System: multi. Provider: gemini. Model: gemini-3.1-flash-lite. Prompt version: multi-v3. Split: hand. Cases: 60.

One sample per case at temperature 0, so the intervals (percentile bootstrap, 95%) reflect variation between cases, not randomness inside the model.

| Metric | Value | 95% interval |
|---|---|---|
| Task success | 0.533 | 0.400 to 0.650 |
| Primary type correct | 0.867 | 0.767 to 0.950 |
| Action correct | 0.533 | 0.400 to 0.650 |
| Urgency correct | 1.000 | 1.000 to 1.000 |
| Human-approval flag correct | 0.667 | 0.533 to 0.783 |
| Urgency correct, model's own value | 0.750 | 0.633 to 0.850 |
| Human-approval flag correct, model's own value | 0.533 | 0.400 to 0.650 |
| Required tools called | 0.417 | 0.300 to 0.550 |
| Required evidence gathered (a PO match counts as a PO lookup) | 0.883 | 0.800 to 0.950 |
| Policy violations (target 0) | 0.000 | 0.000 to 0.000 |
| Cases with a denied write attempt | 0.033 | 0.000 to 0.083 |
| Escalation precision | 0.350 | 0.133 to 0.562 |
| Escalation recall | 0.538 | 0.250 to 0.818 |
| Stopped by a guard | 0.000 | 0.000 to 0.000 |
| LLM calls per case | 7.9 | 7.5 to 8.3 |
| Input tokens per case | 13369.4 | 12474.3 to 14410.1 |
| Output tokens per case | 509.0 | 472.2 to 552.2 |
| Latency per case (ms) | 10514.0 | 9097.9 to 12153.9 |

Notional cost per resolved case: n/a (no price recorded in config/prices.json)

Task success by primary type:

| Type | Cases | Success |
|---|---|---|
| duplicate_invoice | 10 | 0.700 |
| missing_po | 10 | 0.100 |
| partial_delivery | 10 | 0.500 |
| price_mismatch | 10 | 0.500 |
| quantity_mismatch | 10 | 0.600 |
| wrong_supplier_details | 10 | 0.800 |

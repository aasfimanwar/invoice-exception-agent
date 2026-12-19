# p3b-multi-nosup-dev30 (A) against p3b-multi-dev30 (B)

1 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Action correct | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Primary type correct | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Urgency correct | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Urgency correct, model's own value | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Human-approval flag correct, model's own value | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Required tools called | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Required evidence gathered | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Write took effect | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| LLM calls per case | 7.000 | 7.000 | +0.000 | +0.000 to +0.000 |

Success on both: 0. Only A: 0. Only B: 0. Neither: 1.

## Why cases failed

| Reason | A | B |
|---|---|---|
| forced (protocol_error) | 1 | 1 |

## Secondary fields when the action was right

- p3b-multi-nosup-dev30: no case with the right action.
- p3b-multi-dev30: no case with the right action.

## Expected action against chosen action: p3b-multi-nosup-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| raise dispute | 0 | 0 | 0 | 0 | 1 |

## Expected action against chosen action: p3b-multi-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| raise dispute | 0 | 0 | 0 | 0 | 1 |

## Every case

| Case | Type | Expected | p3b-multi-nosup-dev30 | p3b-multi-dev30 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL escalate (forced (protocol_error)) | FAIL escalate (forced (protocol_error)) |

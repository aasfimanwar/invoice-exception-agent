# p3b-single-dev30 (A) against p3b-multi-dev30 (B)

1 cases in common. Differences are B minus A, with a paired percentile bootstrap (95%) over cases: one run per case, so the interval shows case-to-case variation only.

| Metric | A | B | B - A | 95% interval |
|---|---|---|---|---|
| Task success | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| Action correct | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Primary type correct | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Urgency correct | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Human-approval flag correct | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Urgency correct, model's own value | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Human-approval flag correct, model's own value | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Required tools called | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Required evidence gathered | 1.000 | 0.000 | -1.000 | -1.000 to -1.000 |
| Write took effect | 0.000 | 0.000 | +0.000 | +0.000 to +0.000 |
| LLM calls per case | 6.000 | 7.000 | +1.000 | +1.000 to +1.000 |

Success on both: 0. Only A: 0. Only B: 0. Neither: 1.

## Why cases failed

| Reason | A | B |
|---|---|---|
| forced (protocol_error) | 0 | 1 |
| right action, write did not take effect | 1 | 0 |

## Secondary fields when the action was right

- p3b-single-dev30: 1 cases with the right action; approval flag right in 1, urgency right in 1.
- p3b-multi-dev30: no case with the right action.

## Expected action against chosen action: p3b-single-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| raise dispute | 0 | 0 | 0 | 1 | 0 |

## Expected action against chosen action: p3b-multi-dev30

| Expected \ chosen | approve within tolerance | request correction | route to buyer | raise dispute | escalate |
|---|---|---|---|---|---|
| raise dispute | 0 | 0 | 0 | 0 | 1 |

## Every case

| Case | Type | Expected | p3b-single-dev30 | p3b-multi-dev30 |
|---|---|---|---|---|
| C-0015 | duplicate_invoice | raise_dispute | FAIL raise_dispute (right action, write did not take effect) | FAIL escalate (forced (protocol_error)) |

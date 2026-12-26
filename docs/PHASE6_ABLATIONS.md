# Phase 6: ablations on `hand`

Three systems, same 60 `hand` cases, one run per case at temperature 0, scored against the generator
labels. Runs: `p3c-single-hand` (single-v3), `p3c-multi-nosup-hand` (multi-v3, no supervisor, no
triage) and `p3c-multi-hand` (multi-v3 with supervisor, no triage). Settings were frozen before these
runs (ADR-033). Comparisons are paired over cases; intervals are percentile bootstraps (95%) from
`scripts/compare_runs.py` unless marked as derived. Synthetic data, one run each: these are
measurements on this dataset, not general claims.

## Results on all 60 cases

| Metric | Single | Multi, no supervisor | Multi, with supervisor |
|---|---|---|---|
| Task success | 0.467 | 0.517 | 0.533 |
| Primary type correct | 0.733 | 0.867 | 0.867 |
| Human-approval flag correct | 0.717 | 0.700 | 0.667 |
| Required tools called | 0.283 | 0.400 | 0.417 |
| Required evidence gathered | 0.783 | 0.867 | 0.883 |
| Write took effect | 0.517 | 0.550 | 0.567 |
| LLM calls per case | 3.217 | 5.750 | 7.900 |
| Policy violations | 0 | 0 | 0 |

Paired differences in task success (B minus A):

| A | B | Difference | 95% interval | Cases only A / only B |
|---|---|---|---|---|
| Single | Multi, no supervisor | +0.050 | -0.083 to +0.183 | 7 / 10 |
| Multi, no supervisor | Multi, with supervisor | +0.017 | -0.050 to +0.083 | 2 / 3 |
| Single | Multi, with supervisor | +0.067 | -0.083 to +0.217 (derived) | not computed |

Primary type correct, single against multi without supervisor: +0.133 (95% interval +0.033 to +0.233).
LLM calls per case, multi without supervisor against with supervisor: +2.150 (+1.833 to +2.500).

## The 30 cases not used in development

All 30 development cases are inside `hand`, so the 60-case results are not fully independent of
development. Derived from the per-case tables (not a separate run): task success on the other 30
cases was 12 of 30 (0.400) for single, 16 of 30 (0.533) for multi without supervisor and 16 of 30
(0.533) for multi with supervisor.

| A | B | Difference on the 30 unseen cases | 95% interval (derived) |
|---|---|---|---|
| Single | Multi, no supervisor | +0.133 | -0.033 to +0.300 |
| Multi, no supervisor | Multi, with supervisor | +0.000 | -0.100 to +0.100 |
| Single | Multi, with supervisor | +0.133 | -0.067 to +0.333 |

The derived intervals use the same method as `compare_runs.py` (paired percentile bootstrap, 10,000
resamples, seed 0). The same code reproduces the script's intervals on all 60 cases.

## Escalation behaviour

From the confusion matrices in the compare reports (13 cases whose expected action is escalate):

| System | Escalated correctly | Cases escalated | Recall | Precision |
|---|---|---|---|---|
| Single | 1 | 5 | 0.077 | 0.200 |
| Multi, no supervisor | 5 | 11 | 0.385 | 0.455 |
| Multi, with supervisor | 7 | 20 | 0.538 | 0.350 |

## Reading

- Multi-agent identifies the primary type better than single-agent (interval excludes zero) and
  escalates far more of the cases that need it. Its task success is higher by 0.05 on 60 cases, but the
  interval includes zero, so this does not show a success gain. It uses about 1.8 times the calls.
- The supervisor adds one success in 60 for about 2.2 more calls per case (interval includes zero;
  no difference on the 30 unseen cases). It moves the system towards escalating more: recall rises
  from 0.385 to 0.538 while precision falls from 0.455 to 0.350, because it escalates 20 cases
  instead of 11. Whether that is better depends on how costly a needless escalation is.
- Phase 4 found no confidence threshold that would justify automation for the multi-agent system
  without supervisor, so these accuracy levels do not support acting without a person.

## Claims this supports, and does not

Supported: multi-agent identifies the primary type more often than single-agent on this set; all
three systems produced no policy violations (the gate held); the supervisor costs about 2 more calls
per case. Not supported: that multi-agent, or the supervisor, improves task success.

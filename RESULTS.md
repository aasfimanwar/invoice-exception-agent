# Results

Rule: only numbers produced by runs are recorded here. Nothing is estimated.
LITE and FULL profiles are reported in separate tables, with exact model names, versions and
dates. Cost is notional cost at list price; store the price table and its date below.

## Peak memory per phase

Measured on the target machine (Windows, 8 GB RAM, Docker/WSL2 capped at about 3 GB).

| Phase | Profile | Peak memory | Command / run id | Date |
|---|---|---|---|---|
| 0 | n/a | no runs | | |
| 1 | n/a | measure on the target machine | `uv run python scripts/measure_peak_memory.py -- uv run pytest -q` | |

## Price table (for notional cost)

| Provider | Model | Input price | Output price | Source URL | Date read |
|---|---|---|---|---|---|

## Run log

| Run id | Phase | Profile | System under test | Judge | Cases | Requests used | Date |
|---|---|---|---|---|---|---|---|
| p3b-single-dev30 | 3 | LITE | single-v2, gemini-3.1-flash-lite | none | 30 | see `runs/usage.jsonl` | see run report |
| p3b-multi-nosup-dev30-r2 | 3 | LITE | multi-v2 without supervisor, gemini-3.1-flash-lite | none | 30 | see `runs/usage.jsonl` | see run report |
| p3c-single-dev30 | 3 | LITE | single-v3, gemini-3.1-flash-lite | none | 30 | see `runs/usage.jsonl` | 2026-12-14 |
| p3c-multi-nosup-dev30 | 3 | LITE | multi-v3 without supervisor, gemini-3.1-flash-lite | none | 30 | see `runs/usage.jsonl` | 2026-12-14 to 2026-12-15 |
| p3c-multi-dev30 | 3 | LITE | multi-v3 with supervisor, gemini-3.1-flash-lite | none | 30 | see `runs/usage.jsonl` | 2026-12-15 |
| p3c-single-hand | 3 | LITE | single-v3, gemini-3.1-flash-lite | none | 60 | see `runs/usage.jsonl` | 2026-12-15 |
| p3c-multi-nosup-hand | 3 | LITE | multi-v3 without supervisor, gemini-3.1-flash-lite | none | 60 | see `runs/usage.jsonl` | 2026-12-15 |
| p4-multi-dev | 4 | LITE | multi-v3 without supervisor, gemini-3.1-flash-lite | none | 205 | see `runs/usage.jsonl` | 2026-12-20 to 2026-12-22 |

## Phase 3 results

One run per case at temperature 0, scored against the generator labels. Hand-label agreement
with those labels is in `docs/LABEL_QUALITY.md` and `docs/LABEL_QUALITY_FINDINGS.md`. Every
number below is copied from a run report or a compare report. Cost is not recorded
(`config/prices.json` has no price).

### Development set (`dev_subset`, 30 cases; no tuning after ADR-033)

| Run | Prompt | Task success | Action correct | Primary type | Human-approval flag | Write took effect | Evidence gathered | LLM calls per case | Policy violations |
|---|---|---|---|---|---|---|---|---|---|
| p3b-single-dev30 | single-v2 | 0.233 | 0.533 | 0.833 | 0.733 | 0.333 | 0.833 | 3.533 | 0 |
| p3c-single-dev30 | single-v3 | 0.533 | 0.533 | 0.733 | 0.833 | 0.567 | 0.833 | 3.300 | 0 |
| p3b-multi-nosup-dev30-r2 | multi-v2, no supervisor | 0.467 | 0.467 | 0.767 | 0.800 | 0.500 | 0.833 | 5.433 | 0 |
| p3c-multi-nosup-dev30 | multi-v3, no supervisor | 0.500 | 0.500 | 0.833 | 0.700 | 0.533 | 0.867 | 5.733 | 0 |
| p3c-multi-dev30 | multi-v3, supervisor | 0.533 | 0.533 | 0.833 | 0.667 | 0.567 | 0.867 | 8.000 | 0 |

Paired differences (B minus A, percentile bootstrap 95% over cases):

| A | B | Task success difference | 95% interval |
|---|---|---|---|
| p3b-single-dev30 | p3c-single-dev30 | +0.300 | +0.100 to +0.500 |
| p3c-single-dev30 | p3c-multi-nosup-dev30 | -0.033 | -0.233 to +0.167 |
| p3c-multi-nosup-dev30 | p3c-multi-dev30 | +0.033 | -0.067 to +0.167 |
| p3b-multi-nosup-dev30-r2 | p3c-multi-nosup-dev30 | +0.033 | -0.167 to +0.233 |

The single-agent gain from v2 to v3 is the executor: action accuracy is unchanged (0.533) and the
share of cases whose write took effect rose from 0.333 to 0.567.

### Validation set (`hand`, 60 cases, run once with the settings above)

| Metric | single-v3 (p3c-single-hand) | multi-v3, no supervisor (p3c-multi-nosup-hand) |
|---|---|---|
| Task success | 0.467 (0.333 to 0.583) | 0.517 (0.383 to 0.634) |
| Action correct | 0.467 | 0.517 |
| Primary type correct | 0.733 | 0.867 |
| Human-approval flag correct | 0.717 | 0.700 |
| Required tools called | 0.283 | 0.400 |
| Required evidence gathered | 0.783 | 0.867 |
| Write took effect | 0.517 | 0.550 |
| Escalation precision | 0.200 | 0.455 |
| Escalation recall | 0.077 | 0.385 |
| Policy violations | 0 | 0 |
| LLM calls per case | 3.217 | 5.750 |

Paired difference in task success, multi minus single: +0.050 (95% interval -0.083 to +0.183).
Success on both 21, only single 7, only multi 10, neither 22.

Task success by primary type (10 cases each):

| Type | single-v3 | multi-v3, no supervisor |
|---|---|---|
| duplicate_invoice | 0.700 | 0.700 |
| missing_po | 0.200 | 0.000 |
| partial_delivery | 0.500 | 0.300 |
| price_mismatch | 0.500 | 0.600 |
| quantity_mismatch | 0.500 | 0.700 |
| wrong_supplier_details | 0.400 | 0.800 |

Derived by subtraction (not a separate run): the 30 `hand` cases that are not in `dev_subset`
were never used during development. On those, single-v3 succeeded on 12 of 30 (0.400) and
multi-v3 without supervisor on 16 of 30 (0.533). The 30 development cases replay their
recordings. Treat the unseen-30 figures as the cleaner estimate.

Stage report for p3c-multi-nosup-hand: the investigator reported the true type in 52 of 60 cases;
the resolver chose the right action in 31 of 60, in 25 of the 52 cases with the true type, and in 6
of 8 cases where the investigator reported another type.

The supervisor was not run on `hand`. Its effect is measured in Phase 6.

## Phase 4 results: confidence score and automation threshold

System: multi-agent without supervisor (`p4-multi-dev`, all 205 dev cases; task success 0.566 against generator labels, 0 policy violations). The confidence score is a logistic model over one extra model request per case (the model's own rating of its decision) and four code signals. Cap: at most 5% wrong among automated cases, fixed before the run. Full tables: `runs/p4-multi-dev/calibration.md` and `calibration_check.md`.

| Step | Cases | Eligible to automate | Automated | Threshold | Brier score |
|---|---|---|---|---|---|
| Fit on dev cases outside `hand` (in-sample) | 145 | 77 | 0 | none | 0.220 |
| Check on `hand`, against the hand labels | 60 | 37 | 0 | none | 0.257 |

Score bins (accuracy of the multi-agent action in each bin):

| Score | Fit: cases | Fit: accuracy | `hand`: cases | `hand`: accuracy |
|---|---|---|---|---|
| 0.0 to 0.2 | 8 | 0.000 | 2 | 0.000 |
| 0.4 to 0.6 | 18 | 0.278 | 14 | 0.500 |
| 0.6 to 0.8 | 119 | 0.672 | 44 | 0.477 |

Derived from the tables above (not a separate run): always predicting the average accuracy gives a Brier score of 0.243 on the fit set and 0.249 on `hand`. The score is slightly better than that in-sample and not better on `hand`. Accuracy on `hand` against the hand labels is 28 of 60; against the generator labels the same run scored 31 of 60. The three-case difference is C-0115, C-0132 and C-0185, where the AI-drafted hand labels differ from the generator (`docs/LABEL_QUALITY_FINDINGS.md`).

Reading: with these signals the system cannot separate its right decisions from its wrong ones well enough for any automation at a 5% error cap. Nothing is automated on the confidence score. This does not hold back writes that the policy gate allows during the agent run (ADR-040). The cap and the signals were not changed after the `hand` check.

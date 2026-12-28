# Phases and approval log

I review and approve each phase. After every phase: summary, test and eval results, peak memory,
open risks. Do not start the next phase before approval.

| # | Phase | Acceptance | Status | Approved on |
|---|---|---|---|---|
| 0 | Requirements, taxonomy, policy document, ADRs | approved | approved | 2026-11-22 |
| 1 | Synthetic data generator, mock APIs, labelled eval set | suite committed | approved (hand labels due before Phase 4) | 2026-11-28 |
| 2 | Single-agent baseline with eval | baseline report | in progress: Gemini probe passed and the dev30 baseline is recorded (review pending); Groq probe still failing (ADR-025) | |
| 3 | Multi-agent graph with checkpointing and tracing | tests pass | built; v3 recorded on `dev_subset` and validated once on `hand` (ADR-034); label quality in `docs/LABEL_QUALITY.md`; awaiting review | |
| 4 | Confidence scoring and escalation threshold | calibration report | built and calibrated on dev outside `hand`, checked on `hand`: no threshold meets the 5% cap, nothing is automated on confidence (ADR-035; policy-allowed writes still run, ADR-040); awaiting review | |
| 5 | Approval UI and audit trail | demo works | built (queue, audit trail, API, UI); build and unit tests pass; owner click-through 2026-12-28: tier refusal, approve, reject and audit trail worked (limits in ADR-040); awaiting review | |
| 6 | Ablations: single vs multi-agent, with/without verifier | table with CIs | run once on `hand` (single, multi without supervisor, multi with supervisor); table in `docs/PHASE6_ABLATIONS.md`; awaiting review | |
| 7 | MCP integration (wrapper inside this repo) | parity with direct tools | built; parity tests pass (ADR-036); replay of 941 saved tool calls from `p4-multi-dev` gave 0 differences; awaiting review | |
| 8 | Security tests, docs, CLAIMS.md | README complete | injection suite, security tests and report scripts built (ADR-037); injection run done (`docs/PHASE8_RESULTS.md`), README and CLAIMS.md written; awaiting review | |

Full eval runs happen only at the end of Phases 2, 4 and 6, with prompts and tool schemas frozen.

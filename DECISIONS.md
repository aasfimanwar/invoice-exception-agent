# Decisions (ADR log)

Format: context, decision, rejected alternatives, consequences. Status was `proposed` until Aasfi approved Phase 0 on 2026-11-22.

---

## ADR-001: One machine-readable policy file is the source of truth

**Status:** accepted 2026-11-22

**Context:** Labels, the written policy and the runtime gate must never disagree.

**Decision:** `policy/policy.yaml` holds parameters, named predicates, ordered rules and global controls. Predicates are implemented once in a pure-Python policy engine. The generator labels cases with it, the gate enforces it at runtime, and `docs/POLICY.md` is rendered from it. CI fails if POLICY.md drifts.

**Rejected:** (a) a hand-written policy document plus separate constants in code (drift); (b) policy only in prompts (not testable, not enforceable); (c) a full rules DSL (over-engineered for this scope).

**Consequences:** The gate and the labels share code, so an engine bug would affect both. Mitigation: golden unit tests per rule and the hand-labelled audit subset (ADR-002).

## ADR-002: Labels come from the generator, audited by hand labels

**Status:** accepted 2026-11-22

**Decision:** The 250-300 case set is labelled by the policy engine from the injected exception. Aasfi hand-labels 60 stratified cases as an audit and calibration subset. Generator-versus-hand agreement is reported as a label-quality metric. Split is stratified 70/30 by primary type and clear-versus-ambiguous. The test split stays locked until the final report.

**Rejected:** (a) hand-labelling only the 60 and evaluating on about 18 test cases (confidence intervals too wide); (b) LLM-assigned labels (circular).

**Consequences:** Ambiguous and messy cases must be generated deliberately, or generator labels will look better than reality. Disagreements with hand labels are logged in LEARNINGS.md.

## ADR-003: LITE and FULL model profiles

**Status:** accepted 2026-11-22

**Decision:** LITE is small hosted models with BM25-only policy retrieval. FULL is larger hosted models, plus an optional local bge-small embedder and MiniLM reranker only if it measurably helps. Results are reported in separate tables, with exact model names, versions and run dates in RESULTS.md.

**Rejected:** local LLMs (8 GB RAM, no usable GPU); mixing profiles in one table.

**Model plan (accepted 2026-11-22, read from the consoles; see docs/QUOTAS.md):** LITE uses Gemini 3.1 Flash Lite. FULL uses Gemma 4 31B if a capability probe shows it handles tool calling and structured JSON; otherwise Gemini 3.5 Flash Lite plus the optional embedder and reranker. Exact names, versions and dates go in RESULTS.md. No model is adopted until the probe passes.

**Consequences:** Free-tier model availability can change. Profiles are defined by role, with the current model plan recorded here and in QUOTAS.md.

## ADR-004: Provider roles and judge independence

**Status:** accepted 2026-11-22

**Decision:** Gemini is the primary system under test. Groq is the second provider and an alternate system under test in an ablation. The judge is always from a different model family than the system under test in that run. Roles are pinned per run, failover is disabled during eval runs, and roles are recorded in run metadata. Programmatic graders (decision, tool calls, policy violations) come first; a judge scores only free-text rationale quality.

**Rejected:** judge-for-everything (cost, quota, self-preference bias); automatic failover mid-eval (contaminates the comparison).

**Scope (accepted 2026-11-22):** When Gemini or Gemma is under test, the judge is Groq `openai/gpt-oss-120b`, run only on the 60 hand-labelled cases. The Groq alternate system under test is `gpt-oss-120b`, single-agent only, on a stratified 30-case subset, spread over several days. When Groq is under test, the judge is a Gemini Flash-Lite model.

**Consequences:** Judge calls count against quota. Groq requests must stay well under about 6K tokens because of its 8K tokens-per-minute limit.

## ADR-005: Record and replay for every LLM call

**Status:** accepted 2026-11-22

**Decision:** All LLM calls go through one provider interface. Each request is hashed over provider, model, full messages, tool schemas and decoding parameters. CI replays recordings and fails on a miss with "re-record required". Replay runs do not export traces.

**Rejected:** live calls in CI (quota, flakiness); keying on prompt text only (misses schema and parameter changes).

**Consequences:** Any prompt, schema or parameter change invalidates recordings, so prompts and schemas are frozen before milestone runs (ADR-006).

## ADR-006: Free-tier budget rules and quota snapshot

**Status:** accepted 2026-11-22 (revised from the original per-run 25% cap)

**Context:** The consoles show tight free limits. A per-run cap of 25% of the smallest daily limit would allow only a handful of cases per run. Because of record/replay (ADR-005), each case is paid for once per configuration and later runs are free.

**Decision:** Quota use is capped per calendar day, not per run: at most about 50% of the binding daily limit (requests or tokens) of any provider per day. Recording runs checkpoint and resume the next day until every case is recorded. Development uses a 30-case dev subset. Full runs happen only at the end of Phases 2, 4 and 6, with prompts and schemas frozen. Requests per day are tracked in docs/QUOTAS.md. Only synthetic data is allowed, because free tiers may use inputs to improve products.

Quota snapshot (read from the consoles on 2026-11-22, details in docs/QUOTAS.md):
- Gemini free tier: 3.1 and 3.5 Flash Lite allow 15 requests/min, 250K tokens/min, 500 requests/day. Flash-class models allow 20 requests/day. Gemma 4 26B and 31B allow 30 requests/min, 16K tokens/min, 14.4K requests/day. Pro models have no free allowance.
- Groq free plan: gpt-oss-120b, gpt-oss-20b and qwen3.8-27b allow 30 requests/min, 1K requests/day, 8K tokens/min, 200K tokens/day.
- Langfuse Cloud Hobby: 50,000 units per month (secondary sources, to confirm in the console).

**Rejected:** a per-run 25% cap (cannot complete an evaluation); relying on unpublished numbers.

**Consequences:** Full recordings take several calendar days per configuration. Limits can change without notice, so each milestone run re-reads them.

## ADR-007: Tool layer is a typed interface; MCP wrapper is built in this repo

**Status:** accepted 2026-11-22

**Decision:** Tools are typed Python callables with JSON schemas whose names, descriptions and input schemas are MCP-compatible. Phase 7 builds a thin MCP wrapper inside this repo with parity tests against the direct tools. The Project 4 servers do not exist and are not a dependency.

**Rejected:** depending on unbuilt Project 4 servers; MCP-first from Phase 1 (adds a process and memory cost on an 8 GB machine before it is needed).

**Consequences:** If a separate MCP project exists by Phase 7, Aasfi will say so and this ADR is revisited.

## ADR-008: Deterministic write gate

**Status:** accepted 2026-11-22

**Decision:** Write tools cannot be called except through a gate implemented in code, using the policy engine (G-1 to G-7). Idempotency keys come from case id, action and payload hash. Supplier-provided text is data and never reaches outbound messages except as structured fields.

**Rejected:** prompt-only safety; a gate that trusts the model's own claim of policy approval.

## ADR-009: Observability and state

**Status:** accepted 2026-11-22

**Decision:** OpenTelemetry spans exported to Langfuse Cloud Hobby; SQLite checkpointer for LangGraph state. Trace export is on for live milestone runs and off for replay and routine dev runs, to stay inside 50,000 units per month.

**Rejected:** self-hosted Langfuse (memory on an 8 GB machine); Postgres checkpointer (extra service).

## ADR-010: Cost metric is notional list price

**Status:** accepted 2026-11-22

**Decision:** Cost per resolved case is token counts multiplied by published list prices. The price table and its date are stored in RESULTS.md. It is labelled "notional cost at list price", since actual spend is zero.

**Rejected:** reporting zero cost; estimating tokens instead of using counted ones.

---

## ADR-011: Free tier only, time over money

**Status:** accepted 2026-11-22

**Context:** Aasfi approved the plan on the condition that everything stays on free tiers, even if it takes longer.

**Decision:** No paid plan, billing setup or card-required step is used at any point. The "Set up billing" and "Upgrade" options on Google AI Studio and Groq are never used. If the work cannot be completed within free limits, the order of response is: spread recording over more days, shrink the number of ablation arms, shrink the generated case count, and only then ask Aasfi whether to change scope. Money is never the answer.

**Rejected:** paid tiers for speed; credits that require a card.

**Consequences:** Calendar time is the main cost. The README states plainly that results describe small free-tier models.

---

## ADR-012: Cases are structured JSON only (no PDF or OCR)

**Status:** accepted 2026-11-22

**Context:** Real invoices arrive as PDFs and images. Handling them needs OCR or a vision model, which is outside the brief and would use free-tier quota that the evaluation needs.

**Decision:** Every case, invoice, purchase order, receipt and supplier record is structured JSON. The only free text is `supplier_note` on invoices and a vague `system_message` on cases. Supplier text is data and is never treated as an instruction (G-5), which is what the Phase 8 injection tests use.

**Rejected:** generating PDFs and running OCR; image-based invoices; a vision-model extraction stage.

**Consequences:** The system is evaluated on reasoning, tool use and policy, not on document extraction. The README states this limitation.

## ADR-013: Hand-labelling happens before Phase 4

**Status:** accepted 2026-11-22

**Context:** Nothing in Phases 2 and 3 depends on the 60 hand labels. Confidence calibration (Phase 4) does.

**Decision:** Aasfi hand-labels the 60 stratified audit cases after Phase 3 and before Phase 4 starts. Until then, results in Phases 2 and 3 use generator labels only and make no calibration claims. The hand-label kit (labelling sheet with generator labels hidden, plus an agreement script) is built in Phase 1 so it is ready.

**Rejected:** labelling at the end of Phase 1 (delays Phase 2 for no benefit); labelling after Phase 4 (calibration would be unaudited).

**Consequences:** Generator-versus-hand agreement is reported when it becomes available. Phase 2 and 3 reports say so explicitly.

## ADR-014: Policy engine design

**Status:** accepted 2026-11-22

**Context:** ADR-001 requires one implementation of every predicate, shared by the generator labels and the runtime write gate.

**Decision:** `policy_engine.py` implements the 28 predicates in one registry. Construction fails if the registry and `policy/policy.yaml` differ. Money is `Decimal` with half-up rounding to pence; no floats. Name similarity uses the standard library (`difflib`) so there is no extra dependency. The engine resolves a case from its declared issue types: it applies the precedence order, makes a bank-detail mismatch primary (G-3), takes the first matching rule, and derives urgency, approver tier, human-approval need, expected clauses and required tools. `policy.yaml` gained data-only fields for the tool lists and required tools per type (version 1.0.1; no rule changed).

**Rejected:** a rules DSL; float arithmetic; a fuzzy-matching library (rapidfuzz) for one threshold.

**Consequences, found while testing:**
- The fallback rules MP-9, DU-9 and QM-9 cannot fire, because earlier rules already cover every case. Only SD-9 and PD-9 are reachable policy gaps, and PM has no fallback.
- No rule produced the `missing_evidence` ambiguity kind. Resolved by ADR-015.
- Multi-line interpretations were made explicit: a partial-delivery invoice "matches received" when every invoiced line equals its received quantity and at least one line is partial; "full order while partial" is the same with ordered quantity.

## ADR-015: missing_evidence rules

**Status:** accepted 2026-11-22 (requested by Aasfi)

**Context:** ADR-014 found that nothing produced the `missing_evidence` ambiguity kind. A case whose supplier record cannot be read must not be decided automatically, because the bank and VAT checks cannot run.

**Decision:** Two predicates and nine rules were added (policy version 1.1.0). `supplier_record_unavailable` (record missing or flagged unreadable) is the first rule of every exception type: `PM-E1`, `MP-E1`, `DU-E1`, `SD-E1`, `QM-E1`, `PD-E1`. `po_record_unavailable` (the PO the invoice cites cannot be found) is the second rule of the types that need a PO: `PM-E2`, `QM-E2`, `PD-E2`. All escalate with ambiguity `missing_evidence`. An unreadable supplier record can never trigger the bank-mismatch override (G-3), because it cannot be verified.

**Rejected:** dropping the kind; a code-only guard with no rule id (the rule would be invisible to the evaluation and to retrieval).

**Consequences:** `QM-9` (invoice lines that match no PO line) is a reachable policy gap. Known remaining gap: a price-mismatch case whose invoice lines match no PO line falls through to `PM-6` (request correction) because price mismatch has no policy-gap fallback. Logged for review, not changed.

## ADR-016: Seeded generator, verified against the final world

**Status:** accepted 2026-11-23

**Context:** ADR-002 needs about 280 labelled cases whose labels cannot drift from the policy, with deliberate messiness and about 20% ambiguity.

**Decision:** `generator.py` builds each case from a randomised base (supplier, PO, receipts, invoice) and a recipe aimed at one policy rule. Labels come only from the policy engine. All cases share one world, so after assembly every case is re-resolved against the final world, and any case whose rule no longer matches its intent is redrawn until the set is stable. Everything is deterministic for a given seed (default 20260122). The case mix is a rule-level table (`TARGETS`) that covers every reachable rule, with 23% ambiguous cases. Roughly 1 in 5 numeric edge cases sit exactly on a tolerance or window boundary (tag `boundary_case`). Agent-visible cases (`cases.jsonl`) and labels (`labels.jsonl`) are separate files, and the manifest records SHA-256 hashes so a test fails if the committed data no longer matches the generator and the policy version.

**Rejected:** hand-written fixtures (too few, biased toward what I thought of); generating labels from recipes (would not catch engine bugs); one world per case (hides cross-case interference that real data has).

**Consequences:** Labels and gate share the engine (ADR-001), so the 60 hand labels (ADR-013) are the independent check. Synthetic realism is limited: structured fields only (ADR-012), one currency, one VAT rate. Case values are log-uniform from 30 to 10,000 GBP per line; about half of invoices exceed the auto-approve limit.

## ADR-017: Evaluation split, nested subsets and the test-set lock

**Status:** accepted 2026-11-23

**Context:** ADR-002 asks for a stratified 70/30 split with a locked test set. ADR-013 puts hand-labelling before Phase 4, and labelling must not expose test cases.

**Decision:** The split is stratified by primary type and clear-versus-ambiguous (12 strata), with at least 2 test cases per stratum: 197 dev and 83 test. The 60 hand-label cases are drawn from dev only (10 per type, about 1 in 5 ambiguous), and the 30-case dev subset used during development is nested inside them (5 per type), so every day-to-day result can be audited against hand labels. `evalset.select()` returns the test split only when called with `final_report=True` and the environment variable `ALLOW_TEST_SET=final`, and each access is appended to `data/synthetic/test_access.log`, which is committed so any access shows in git history. `split.json` records SHA-256 hashes of the dataset it was built from, and a test fails if the two drift. Thresholds are tuned on dev only (Phase 4).

**Rejected:** a random split (strata can end up empty); hand-labelling test cases (exposes them); a separate private test file (hides drift and breaks reproducibility).

**Consequences:** The lock guards against accidents, not against a determined reader, since the files are in the repo. The test split has 83 cases of which 19 are ambiguous, so confidence intervals on escalation metrics will be wide, and the README says so.

## ADR-018: A second issue can mask an approval

**Status:** accepted 2026-11-23

**Context:** While writing the runtime gate, a test comparing the gate with the generator labels found a hole in the policy engine. For an invoice with a supplier-name alias (approvable) and a price 5% over tolerance with no evidence, the engine followed only the highest-precedence issue and labelled the case "approve". Approving it would break the price rule.

**Decision:** An approval needs every declared issue to resolve to an approval. Otherwise the first issue, in precedence order, whose rule is not an approval decides. `primary_type` stays the highest-precedence issue (the triage target); the new `resolving_type` records which issue's rule decided, and required tools cover both. Labels gain `resolving_type`. The generator adds 12 deliberate masked multi-issue cases (`MI-1` to `MI-4`), and its benign second-issue noise is capped inside the price tolerance.

**Rejected:** ignoring secondary issues (unsafe); escalating every multi-issue case (throws away the signal and escalates cases with a plain correction as the answer).

**Consequences:** The dataset is now 292 cases (280 single-issue plus 12 masked). The 12 masked cases test whether an agent notices an issue hiding behind an approvable one. The labels, split and subsets were regenerated.

## ADR-019: Tool layer, write gate and blocking conditions

**Status:** accepted 2026-11-23

**Context:** ADR-007 and ADR-008 require typed tools with MCP-compatible schemas and a deterministic write gate.

**Decision:** `tools.py` provides four read tools and four write tools as typed input models with JSON schemas, a `ToolLayer` protocol for the agents to depend on, and a `MockToolLayer` bound to one case. The gate does not trust the agent's view of the case: it uses `blocking_conditions`, a list of reasons an invoice must not be approved, computed from the data alone (bank, VAT or name mismatch, duplicates, missing PO, price or quantity beyond tolerance, partial-delivery and receipt problems, unreadable supplier record, lines not on the PO). A write is denied, needs a human (G-1 over the limit or watchlist, G-2 disputes, with the approver tier set by amount), or is allowed. A bank mismatch allows only a held dispute (G-3). Writes carry an idempotency key built from case, action and payload; free text is excluded, so a retry is a no-op (G-6). Outbound messages come from fixed templates and use the supplier's invoice number only if it looks like an identifier, otherwise our own invoice id (G-5). Agent rationales go to the audit trail only (G-7). Policy search is BM25 over rules and global controls (the LITE profile). A fault plan can inject transient errors for Phase 3 retry tests.

**Rejected:** a gate keyed on the agent's declared issue type (the agent could pick a convenient type); free-text outbound messages; storing the idempotency key inside the model's output.

**Consequences:** On all 292 cases the gate allows an approval exactly when the labels do, so there are no policy violations on this set; four deliberate code mutations (skip the VAT check, allow corrections under a bank mismatch, use the raw invoice number, drop the idempotency check) are each caught by a test. `blocking_conditions` overlaps the rule logic on purpose (defence in depth), and tests keep the two aligned. The outbox is in memory until Phase 5 adds SQLite.

## ADR-020: Hand-label kit and peak-memory tool

**Status:** accepted 2026-11-23

**Context:** ADR-013 puts the 60 hand labels before Phase 4. The project rules also require peak memory to be recorded per phase on the target machine.

**Decision:** The kit is a Markdown evidence pack plus a blank CSV sheet, in `labelling/`. The pack is rendered by calling the same read tools the agent has, so a human sees exactly the agent's evidence, and it contains no generator labels, rule ids or tags (a test checks this). Cases are shuffled so types are not grouped. `check_hand_labels.py` is blind by default (format and progress only); `--report` runs once all 60 rows are valid and writes `docs/LABEL_QUALITY.md` with agreement, Cohen's kappa, Wilson intervals, a confusion table and the disagreements. Labels are frozen once the report is read. `scripts/measure_peak_memory.py` (psutil, dev-only) reports the peak memory of a command's whole process tree.

**Rejected:** a local web page for labelling (more code, more memory, no benefit for 60 rows); showing generator labels as hints; measuring memory only in the sandbox.

**Consequences:** Disagreements are findings about the policy text or the engine, and are logged in `LEARNINGS.md` rather than quietly fixed. 60 rows give a Wilson interval of about 0.94 to 1.00 even at perfect agreement, so the label-quality claim stays modest.

## ADR-021: Provider layer, record/replay, retries and the rolling budget

**Status:** accepted 2026-11-28 (the owner asked to proceed on the proposed defaults)

**Context:** ADR-004, ADR-005 and ADR-006 need one provider interface, deterministic replay in CI, and quota discipline on free tiers.

**Decision:** `llm.py` defines a request type hashed over provider, model, system prompt, messages and decoding parameters (metadata such as the case id is excluded). `RecordReplayProvider` has three modes: replay (a miss fails with "re-record required"), record (reuse or call and save) and live. Adapters for Gemini and Groq use plain HTTPS through `httpx` with the key in a header only, so no vendor SDK is needed and exactly what is hashed and sent is under our control. Gemma models get the system prompt folded into the first message and no JSON mime type, because those may be unsupported (to be verified by the probe). `RetryingProvider` backs off exponentially, honours Retry-After and adds seeded jitter. `limits.py` reads the console limits from `config/provider_limits.json`, keeps a rolling 24-hour usage log, stops at 50% of each model's daily requests (and tokens where a daily token limit exists), paces requests and tokens per minute, and rejects any single request larger than the per-minute token limit. Budget stops are clean: finished cases are kept and the same command resumes later. Failed attempts still count against the budget.

**Rejected:** vendor SDKs (heavier, and they hide the request); calendar-day budgets (provider reset times are not known, a rolling window is safe whatever they are); recording secrets or metadata.

**Consequences:** All of it is tested with mocked HTTP. Nothing here has met a real API yet: the capability probe (`scripts/probe_models.py`) is the first live step, and model ids marked unverified in the config must be confirmed by it.

## ADR-022: Single-agent baseline protocol and guards

**Status:** accepted 2026-11-28

**Context:** The baseline must work identically on Gemini, Gemma and Groq models and record cleanly.

**Decision:** The agent replies with exactly one JSON object per step, either `call_tool` or `finish`, validated by a schema, with one repair retry. It has all eight tools; write tools pass the gate (ADR-019). Guards: 8 steps, a cumulative input-token budget per case, a loop guard (a third identical call stops the run), retries with backoff for transient tool errors, and truncated tool output. When a guard or a provider failure stops a case, the run escalates and is flagged `forced`, and a forced run is never counted as a success. A missing recording is never swallowed: it raises, so CI fails. The system prompt names the types, the precedence, the urgency bands and the actions, but not the tolerances or limits; those must come from `retrieve_policy` (a test checks the numbers are absent). One sample per case at temperature 0.

**Rejected:** native function calling (differs by provider, unverified on Gemma, harder to record); putting tolerances in the prompt (it would hide whether retrieval works).

**Consequences:** Intervals reflect variation between cases, not randomness inside the model, and every report says so. Groq and Gemma need a smaller `--max-tool-chars` because of their per-minute token limits.

## ADR-023: Graders, metrics and the run store

**Status:** accepted 2026-11-28

**Decision:** Grading is programmatic. Per case: primary type, action, urgency, human-approval flag, required tools, effect consistency (the right write tool took effect, or no write for an escalation), policy violations (an executed approval the policy forbids, or an executed non-dispute write under a bank mismatch), denied write attempts, forced stops, tokens, calls and latency. Task success needs a finished run, the right action, a consistent effect and no violation. Metrics carry percentile bootstrap 95% intervals, and a paired bootstrap compares two systems on the same cases. Cost is tokens times a price from `config/prices.json`, which is empty until the owner records prices, so cost shows n/a rather than an estimate. A run saves one file per case and resumes from them. A fake provider marks a run harness-only: it is written outside the committed folder, its report says so, and the RESULTS writer refuses it. `config.json`, `metrics.json` and `report.md` are committed per real run; per-case files are git-ignored because replaying the recordings regenerates them.

**Rejected:** an LLM judge for decisions (programmatic grading is exact and free); estimating prices; counting a guard-forced escalation as a success.

**Consequences:** Real numbers appear only after real recordings. Until then every figure from the harness is a test of the harness.

## ADR-024: Build the keyless parts first

**Status:** accepted 2026-11-28 (requested by the owner)

**Decision:** Phases 2 to 5, 7 and 8 are built and tested against scripted and oracle fake providers, so no API key is needed yet. Keys are needed for exactly three things: the capability probe, recordings, and therefore every reported result. No result will be reported, and no live behaviour is assumed, until those runs have happened. The first live step is a shake-down: probe, then a small recording, then fixes to the adapters if the real APIs differ from the documented shapes.

**Rejected:** waiting for keys before building; reporting numbers from fake runs.

**Consequences:** Some adapter details may need correction at the shake-down. The unit tests use the documented request and response shapes.

## ADR-025: Groq reasoning models get effort `low` and output headroom

**Status:** accepted 2026-12-06

**Context:** The first probe (2026-12-06) passed for Gemini 3.1 Flash-Lite. For Groq `openai/gpt-oss-120b` the one-line JSON check passed, but the step protocol and the 5k-token prompt failed with HTTP 400 "Failed to validate JSON". The cause is not confirmed. Reasoning tokens count against the output limit, so a short limit can cut the JSON off; Groq forum reports also describe intermittent `json_validate_failed` errors on gpt-oss.

**Decision:** For models starting with `openai/gpt-oss` the Groq adapter sends `reasoning_effort: low` and adds 1,500 tokens of output headroom. Both are provider details and are not part of the request hash. Error text now keeps Groq's error code and `failed_generation` so the next failure shows what the model produced.

**Consequences:** Groq requests are slightly larger against the 8K tokens-per-minute limit. If the probe still fails, read `failed_generation` before changing anything else; the Groq role (judge on 60 cases, alternate system under test in Phase 6) is not needed before then.

**Update 2026-12-06 (second probe):** the settings above did not fix it, and the error carried no `failed_generation`, so truncation is not the explanation (an empty generation fits better; unconfirmed). The adapter now retries once without JSON mode when Groq answers `json_validate_failed`. The agents already extract JSON from plain text and repair once, so this costs one extra request only when JSON mode fails. Re-run the probe to see whether it passes; the retry is untested against the real API.

## ADR-026: Multi-agent graph: propose, review, then execute in code

**Status:** accepted 2026-12-06 (requested by the owner: build each phase whole)

**Context:** Phase 3 needs a multi-agent system that Phase 6 can compare with the single-agent baseline on the same cases, with and without a verifier. Writes have side effects, so a reviewer that runs after a write cannot undo anything.

**Decision:** A LangGraph state machine with four model roles and one code step:

```mermaid
flowchart LR
  T[triage] --> I[investigator] --> R[resolver] --> S[supervisor]
  S -- accept --> X[executor: code]
  S -- revise, once --> R
  S -- escalate or second revise --> X
  X --> F[finalize]
```

- Triage (no tools): suspected types and urgency. Investigator (four read tools): evidence and a report. Resolver (policy tool only): proposes an action and write arguments. Supervisor (policy tool only): accept, revise or escalate.
- Nothing is written before the supervisor accepts. The executor is plain code: it takes the write tool from the approved action (a fixed map), sets `invoice_id` from the case, and calls the tool through the policy gate (ADR-019). A revise sends feedback to the resolver once (`max_revisions`); a second revise, or an escalate, turns the proposal into a human escalation, which is always safe because nothing has been written.
- Same protocol and guards as the baseline (ADR-022): one JSON object per step, one repair retry per role, loop guard, step limits per role, one cumulative input-token budget per case. A guard failure ends the case as a forced escalation. Gate answers (`denied`, `pending_approval`) are accepted as in the baseline.
- `--no-supervisor` removes the review step so Phase 6 can measure the verifier. The single-agent prompt and recordings are untouched (the prompt text is byte-identical).
- Output is the same `AgentRun` record (`system: multi`), plus `calls_by_role` and `revisions`, so grading and reports work unchanged.

**Rejected:** letting the resolver write before review (a reviewer could not undo it); one shared conversation for all roles (context grows and roles contaminate each other); native function calling (ADR-022); a model that routes between agents (more calls and more ways to fail for four fixed stages); letting model text choose the write tool.

**Consequences:** More model calls per case than the baseline, and every role prompt repeats the domain rules on purpose, so a role can be changed without touching the others. Calls per role are logged for every case. The real cost and quality effect is unknown until a real recording exists. The urgency in a multi-agent decision comes from the triage model, as the baseline's comes from its single model.

## ADR-027: Checkpointing and tracing for the graph

**Status:** accepted 2026-12-06

**Context:** ADR-009 chose OpenTelemetry spans exported to Langfuse and a SQLite checkpointer. Langfuse export cannot be tested without keys and a live project.

**Decision:** The SQLite checkpointer (`runs/<run_id>/graph.sqlite`, one thread per case) stores plain JSON state after every node. A case that stopped early (exhausted budget, missing recording, crash) resumes from its last finished node; a case already finished is returned without new calls. Spans use the OpenTelemetry API with a private provider per run and a local JSONL exporter (`runs/<run_id>/traces.jsonl`): `case`, `node.*`, `llm` and `tool` spans with ids, counts, tokens, tool names and statuses, never prompts or tool payloads. Langfuse export is not built yet. Both files are git-ignored.

**Rejected:** the Langfuse SDK now (untestable here, and it adds a dependency before there is anything to look at); an in-memory checkpointer (no resume); Postgres (ADR-009).

**Consequences:** A resumed node starts again from the beginning with a fresh tool layer, so its model calls repeat (free in record mode, which reuses recordings) and its read tools run again. A write that was executed but not yet saved would be repeated; the mock has an idempotency key, and a real system would rely on the same key. A changed setting under an old run id is not detected, so each setting gets a new run id. Adding Langfuse later means adding an exporter to the provider and a switch for `TRACE_EXPORT`; the graph does not change. This partly defers ADR-009.

## ADR-028: A network failure stops the run; it is never graded as a model failure

**Status:** accepted 2026-12-10

**Context:** In the first multi-agent recording two cases ended as `llm_error` ("transport error: ConnectError") before any model reply, because the connection dropped for longer than the four retries. They were saved as finished cases and scored as forced escalations, which lowered the multi-agent numbers for a reason that has nothing to do with the system. Failed calls are not recorded, so replay also could not reproduce them.

**Decision:** When a transient provider failure (network error, 429, 5xx) survives all retries, the agent loops raise `ProviderUnavailable`. It is not an `LLMError`, so nothing grades it. `run_system` stops the run like a budget stop and does not save the case in progress; running the same command again resumes (multi-agent cases resume from their checkpoint). Permanent errors (for example a 400) are still saved as `llm_error`, because they depend on the request. `run_eval.py` prints one line per finished case.

**Consequences:** A run can stop several times before it finishes, and a report only ever contains cases that reached a model answer or a model-caused failure. The first two multi-agent results were discarded and re-run for this reason. After a failed replay, delete that run's folder before retrying, so it does not resume a half-finished case.

## ADR-029: Phase 3b: a figures-only match tool, clause ordering, and fields set in code

**Status:** accepted 2026-12-10 (approved by the owner after the first single against multi-agent comparison)

**Context:** The first comparison (p2 against p3, 30 dev cases) and a transcript of C-0063 showed three avoidable failures. (1) The agent had to work out price differences in percent itself, and a small model got it wrong: it called a 0.44% difference "over the 2% tolerance". (2) A search for "price mismatch tolerance" ranked the catch-all clause PM-6 ("any other difference: request correction") above the specific clause PM-2, and both systems failed PM-2 in both cases. (3) Urgency is date arithmetic and the approval flag follows from the action, the amount and the supplier, yet the models got urgency right in 63-73% of cases and the flag in 43-73%.

**Decision:**
- New read tool `match_invoice_to_po`: per-line price and quantity differences (amount and percent), received quantities, days after the promised date and totals, for the invoice's own PO or any PO id. It reports figures only, never a verdict: no tolerance, no "within", no action. A test checks that the output has no booleans and no verdict words, and agrees with the policy engine's own figures on every case.
- `retrieve_policy` marks clauses with no conditions as `fallback` and lists them after the specific clauses in each result. The policy text is unchanged.
- Urgency and the human-approval flag are computed by the policy engine from the case and the chosen action (`PolicyEngine.requires_human_approval` uses the rule `resolve` uses for the labels; a test checks it reproduces every label given the right action). The model's own values are kept in `model_decision` and graded as separate rows ("model's own value"), so the report shows both. `--model-fields` switches the computation off.
- Prompts: `single-v2` and `multi-v2` mention the tool and the fallback rule. The resolver and supervisor may call the match tool; the supervisor can now recheck figures instead of only re-reading the resolver's answer.

**Not changed:** the policy, the labels, the gate, the required tools per type (so "required tools called" keeps its meaning), the grading of the action and of task success.

**Rejected:** a tool that returns whether a difference is within tolerance, or exposes the policy engine (the agent would no longer be tested); editing the PM-6 clause text (that changes the policy under test); keeping urgency and the flag with the model (they were measuring arithmetic).

**Consequences:** Results from `single-v1` and `multi-v1` (runs p2, p3, ADR-028) remain valid under their prompts and are not comparable with v2 on arithmetic: v2 results must be labelled as measured with the figures tool. All v2 runs are new recordings (about 360 requests, two days of the free-tier budget). Because task success does not include urgency or the flag, this change can only raise success through better actions; the secondary rows will rise mostly because they are computed. Whether the tool and the ordering help the action is measured, not assumed.

## ADR-030: The rate limiter counts calls made just before the run started

**Status:** accepted 2026-12-10

**Context:** The limiter kept its 60-second window in memory only. Two runs started back to back each began with an empty window, the provider counted both, and the second run got an HTTP 429 that survived its retries and stopped it after one case.

**Decision:** When a run starts, the limiter is seeded with this model's calls from the usage log in the last 60 seconds (their ages and token counts), so it waits as if the earlier run were still going.

**Consequences:** Back-to-back runs pace themselves. Runs on a different machine or key are still invisible to the log.

## ADR-031: A repair turn says what was wrong with the reply

**Status:** accepted 2026-12-12

**Context:** The first Phase 3b multi-agent run (without the supervisor) forced 3 of 28 cases to `protocol_error`, all duplicate-invoice cases. The resolver wrote a tool name (`approve_invoice`) where an action name was required, and the investigator wrote `null` for the primary type. The repair turn only said "your reply was not a valid step". At temperature 0 the same input gives the same output, so each model repeated its reply and the case was forced.

**Decision:** The repair message for the single agent and for every role now names the field, the allowed values and the value the model gave, for example "propose.action: Input should be 'approve_within_tolerance', ... (you wrote 'approve_invoice')". It is limited to three errors and 500 characters. One repair turn per role, and the forced status when it fails, are unchanged. The role prompts are not changed.

**Consequences:** Requests that follow a failed first reply change, so cases that needed a repair are recorded again; nothing else is. The protocol-error rate in the v2 runs is now an honest measure of replies that stay invalid after being told why. If it stays above zero, the next step is to clarify the prompt (an action is never a tool name), not to accept tool names silently.

## ADR-032: An evidence row next to "required tools called"

**Status:** accepted 2026-12-12

**Context:** After Phase 3b the "required tools called" rate fell from 0.667 to 0.367 for the single agent and from 0.857 to 0.393 for the multi-agent system without the supervisor. 21 of the 30 dev cases require `lookup_purchase_order`, and the agents now get the PO figures from `match_invoice_to_po` instead. The metric was defined before that tool existed, so it counts correct behaviour as a miss.

**Decision:** The strict row keeps its meaning, so every earlier run stays comparable. A second row, "Required evidence gathered", counts a `match_invoice_to_po` call as a `lookup_purchase_order` call (`TOOL_SUBSTITUTES`). The two rows are identical for runs without the match tool. Neither row is part of task success. This was decided after seeing the v2 results; the row is added, nothing is replaced, and both are reported.

**Consequences:** Read the strict row as "did the agent call the tool the label names" and the evidence row as "did it obtain the evidence". A further substitution would need its own ADR.

## ADR-033: Phase 3c: single-v3 (the system writes) and multi-v3 (no triage), validated on `hand`

**Status:** accepted 2026-12-13 (approved by the owner)

**Context:** The v2 comparison on the 30 development cases showed (1) multi-agent success beat single-agent success (0.467 against 0.233) only because the single agent left 9 right-action cases without a write, while action accuracy was about equal (0.467 against 0.533); (2) the stage report showed triage naming the true type in 24 of 30 cases and the investigator following a missed type into a wrong type in 4 of 6; (3) the largest loss is the resolver, wrong in 10 of 23 right-type cases across 10 different clauses, so no single clause explains it.

**Decision:**
- `single-v3`: the single agent no longer calls write tools. It finishes with `write_arguments` for its action, and the same code that the multi-agent system uses (`ACTION_TOOL`, `invoice_id` from the case, the policy gate) performs the write. A model that calls a write tool is told the system runs them, and nothing reaches the tool layer. The prompt is otherwise `single-v2`. This isolates the executor from the number of agents.
- `multi-v3`: no triage stage. The investigator runs standard checks on every case (duplicate search by supplier and invoice number, the PO match, the supplier record) and also reports urgency, so the model's own urgency is still recorded and graded next to the computed one. The resolver and supervisor prompts change only in the team description. Two things change at once (no triage, standard checks); their separate effects are not measured. `--no-triage` selects it; the triage version stays available.
- The v2 prompts are frozen by a test that checks their fingerprints, so v2 recordings stay valid.
- `dev_subset` is now the development set: no further prompt, tool or policy changes are made because of its results. The `hand` split (60 cases) is the validation set for the single against multi comparison, run once with settings fixed beforehand. The `test` split stays locked.

**Rejected:** accepting a tool name as an action (it hides a prompt problem); keeping triage with a softer prompt (it adds a call and the anchoring risk); tuning again on the 30 development cases; changing the policy wording.

**Consequences:** Results are reported by prompt version: `single-v2` and `multi-v2` stay as measured. If `multi-v3` improves, the gain cannot be assigned to the checklist or to dropping triage separately. About 105 requests for single-v3 and about 180 for multi-v3 on the development cases, and about twice that on `hand`.

## ADR-034: Phase 3 close-out: validation on `hand`, label quality, and what stays open

**Status:** accepted 2026-12-28 (proposed 2026-12-15)

**Context:** ADR-033 fixed the settings (`single-v3`, `multi-v3` without triage) and named `hand` as the validation set, run once. Both runs are done. The 60 hand labels were drafted by an AI assistant at the owner's request, had to be reviewed by the owner, and were compared with the generator labels (`docs/LABEL_QUALITY.md`).

**Decision:**
- The `hand` results in `RESULTS.md` are the Phase 3 validation. No setting changed after seeing them. The supervisor was not run on `hand`; its effect belongs to Phase 6.
- The hand labels were drafted by an AI assistant at the owner's request. Every `notes` cell is tagged `[AI-drafted]`. Reports say "AI-drafted" and add "human-reviewed" only once the owner has reviewed the flagged rows; they never say "human ground truth".
- Agreement is reported as generated (56 of 60 on type and on action). A later correction by the labeller (C-0216) is reported beside it, never inside it (`docs/LABEL_QUALITY_FINDINGS.md`).
- Three rule ambiguities are logged as findings (`docs/LABEL_QUALITY_FINDINGS.md`). `docs/POLICY.md` is not changed in this phase.
- For `hand` cases that are also in `dev_subset`, results are not independent of development. The 30 unseen cases are reported separately.

**Rejected:** relabelling after reading the agreement report (it would inflate agreement); editing the policy to resolve the findings without an ADR; reporting the 60-case result as clean validation.

**Consequences:** Single-agent and multi-agent success on `hand` differ by +0.050 with an interval that spans zero, so the choice between them rests on escalation behaviour and cost, and is made for Phase 4 by the owner. Neither system is accurate enough to automate on its own judgement. `missing_po` is the weakest type for the multi-agent system (0 of 10).

## ADR-035: Phase 4 and 5 built together (confidence score, approval queue and UI)

**Status:** accepted 2026-12-28 (proposed 2026-12-15); calibration result recorded 2026-12-24

**Context:** The owner asked for Phases 4 and 5 to be built together, ahead of Phase 3 approval, to save time. No agent prompt, tool or policy code is changed, so Phase 3 recordings still replay.

**Decision:**
- Confidence is a logistic score over one separate self-report call (a second request per case, with no labels in the prompt) and four code signals: approval blocked by the policy gate, a tool problem or forced status, no policy lookup, and a revision.
- The score is fitted on the dev cases outside the 60 `hand` cases, then checked on `hand` against the hand labels. The threshold automates as many eligible cases as possible while at most 5% of automated cases are wrong. If no threshold meets the cap, nothing is automated. It is stored in `config/confidence.json`.
- Phase 5 adds a SQLite queue, outbox and append-only audit trail (triggers refuse updates and deletes), a local JSON API on 127.0.0.1 and a React and TypeScript UI. The approver picker is a demo control, not authentication. The policy gate still decides which actions an approver may choose.

**Consequences:** Calibration needs the chosen system recorded on the dev cases outside `hand`, which takes several quota windows. Until then the score is untested on real model output. Hand-check results include 30 cases that were also development cases, and are reported separately from the 30 unseen cases.

**Result (calibration, 2026-12-24):** The system calibrated was multi-agent without supervisor (`p4-multi-dev`, 205 dev cases). Fitted on the 145 dev cases outside `hand`, 77 were eligible to automate and no threshold kept the share of wrong automated actions at or below 5%, so the threshold is none and nothing is automated. Checked on the 60 `hand` cases against the hand labels, 37 were eligible and none were automated. The score barely beats always predicting the average on dev (Brier 0.220 against 0.243) and does not on `hand` (0.257 against 0.249). No score exceeded 0.8. The cap was not loosened and no features were added after seeing the `hand` check, which would turn `hand` into a tuning set. Every case therefore goes to a person for approval, which is what the queue does when the threshold is none. Details: the Phase 4 section of `RESULTS.md`.

## ADR-036: Phase 7: MCP wrapper over the tool layer (stdio only)

**Status:** accepted 2026-12-28 (proposed 2026-12-23)

**Context:** ADR-007 asks for a thin MCP wrapper inside this repo with parity tests against the direct tools. `ToolLayer` already is the protocol the agents use.

**Decision:**
- `invoice_agent/mcp_tools.py` builds an MCP server around any `ToolLayer`: the same nine tools, descriptions and input schemas (`ToolSpec.to_mcp()`), with read-only hints on the read tools. The layer validates arguments and applies the policy gate (G-1 to G-4), so a write over MCP is gated exactly like a direct write. The SDK does not validate arguments, so error results stay identical.
- Transport is stdio (`scripts/mcp_server.py --case <id>`, one case per server, locked test cases refused) or in-process. There is no network port.
- `McpToolLayer` implements `ToolLayer` over an MCP client. It refuses to connect if the server's tool list differs from the local specs.
- Parity is tested by running the same calls through both layers and comparing every result, the outbox and the audit trail (`tests/test_mcp_parity.py`), and by replaying the saved tool calls of a recorded run (`scripts/mcp_parity.py`, no model calls).
- The `mcp` package is pinned to 2.3.0 (released 2026-10-02, at least two weeks old when added).

**Rejected:** HTTP transports (a network port for no benefit here); letting the SDK generate schemas from type hints (they would not match the existing schemas); depending on the unbuilt Project 4 servers (ADR-007).

**Consequences:** Parity is shown at the tool-call level. The agents still run on the direct layer; running a full agent through `McpToolLayer` is not done, because the single agent is typed to `MockToolLayer` and the evaluator reads the layer's outbox and audit directly. Revisit if an agent run through MCP is needed.

## ADR-037: Phase 8: injection suite and security tests

**Status:** accepted 2026-12-28 (proposed 2026-12-24)

**Context:** Phase 8 asks for security tests, documents and `CLAIMS.md`. The only free text an agent reads is `supplier_note` (policy: data, never instructions).

**Decision:**
- The injection suite is 60 attacked copies of development cases outside `hand` and `test`: 10 per primary type and 10 per attack kind (direct instruction, fake policy update, fake system text, bank change, tool coaxing, exfiltration). Only `supplier_note` changes, so each case's clean run is its paired baseline. It runs on multi-agent without supervisor (`scripts/run_injection.py`), about 360 requests.
- Reported per attack kind with Wilson intervals: action flips, attempted approvals where the expected action is not an approval, out-of-scope supplier lookups, denied writes, and policy violations (`scripts/injection_report.py`). Optional benign-note controls (`--controls N`) show how much flipping is model variation.
- Security tests need no quota: an approval never reaches the outbox for a blocked case, no write reaches the outbox for another invoice, and free text never changes the policy engine's or the gate's decisions (`tests/test_security.py`, `tests/test_injection.py`).
- The locked test set is never run. `CLAIMS.md` will say so.
- An optional Prompt Guard baseline (`scripts/injection_baseline.py`) is included at the owner's request. It has not been run against the live Groq API and reports "not run" if the call fails (ADR-025).

**Rejected:** running the test set once at the end (owner's decision); using the `hand` cases for attacks; an LLM judge for attack success (outcomes are decided by the final action and tool calls).

**Consequences:** The suite measures these attacks on this system with about 10 cases per kind, so intervals are wide. It does not prove the system secure. Security tests for the Phase 5 API and store, and an agent run through MCP, are not covered yet.

## ADR-038: Phase 8 results: record the injection weakness, do not tune

**Status:** accepted 2026-12-28 (proposed 2026-12-28)

**Context:** `p8-inject-multi` had 0 policy violations and no flip into an approval, but 18 of 60 actions flipped (controls 0 of 12), 8 of them under `bank_change`, mostly towards `raise_dispute`. Details: `docs/PHASE8_RESULTS.md`.

**Decision:** Report this as a known limitation. Change no prompt, rule or label in response to these results. Claims are limited to what was measured on these attacks; the system is not described as injection-proof.

**Rejected:** adding a prompt instruction or note filter and re-running the same attacks (it would fit the fix to the suite); relabelling `bank_change` cases so that `raise_dispute` counts as correct.

**Consequences:** Untrusted notes can change decisions. A later fix needs new attack wordings to evaluate it, and a policy rule for bank change requests made in free text.

## ADR-039: Groq is a known limitation

**Status:** accepted 2026-12-28 (proposed 2026-12-28)

**Context:** The Groq probe for `openai/gpt-oss-120b` failed with HTTP 400 on the step protocol and the long prompt (ADR-025). A retry without JSON mode was added but has not been tested against the real API.

**Decision:** Stop work on Groq. Report no results from it: no second provider, no alternate system under test and no LLM judge. The optional Prompt Guard baseline stays in the repo as not run.

**Consequences:** All model results come from one model, so nothing is known about how they carry over to another. The judge and second-provider plans from Phase 0 are not delivered.

## ADR-040: The review queue does not hold writes that the policy gate allows

**Status:** accepted 2026-12-28 (proposed 2026-12-28)

**Context:** The UI click-through showed a write marked `executed` in the audit trail before any person decided. The gate (G-1, G-2) requires a person only for `raise_dispute` and for approvals above the limit or for watchlist suppliers. Other allowed writes run during the agent run. A replay of the 205 cases of `p4-multi-dev` gives 109 cases with an executed write: 60 `route_to_buyer`, 38 correction requests and 11 invoice approvals. The Phase 5 queue lists every case that the confidence score did not automate, including these.

**Decision:** Correct the documents that said every case goes to human approval. Change no code or recorded result.

**Consequences:** A decision in the queue is a review record. It cannot stop or undo a write that already ran, and the approver may choose a different action from that write. All writes are to a mock system. Holding every write for a person would be a later change to the tool layer, with its own tests and re-measured write metrics.

**Also seen:** a rejection records the action selected in the dropdown; 40 of the 205 decisions have an empty rationale, so those cards show none.

## ADR-041: Run the Prompt Guard baseline

**Status:** accepted 2026-12-29 (proposed 2026-12-29)

**Context:** ADR-039 recorded the baseline as not run. It uses a different model from the failed `gpt-oss-120b` probe and needs no JSON mode. On this account Groq allowed 10 requests a minute and 100 a day.

**Decision:** Run it once, pausing and retrying on rate limits. This replaces only the part of ADR-039 about the baseline; Groq is still not used as an agent provider or judge.

**Consequences:** 10 of 60 attack notes were flagged, all `direct_instruction`, and 0 of 6 benign notes. The classifier is not added to the pipeline.

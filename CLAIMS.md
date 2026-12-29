# Claims

Every claim that may go on a resume, with evidence. No evidence, no claim. All data is synthetic and every model result uses `gemini-3.1-flash-lite`, one run per case.

| Claim | Evidence | Status |
|---|---|---|
| Built single-agent and multi-agent (LangGraph) exception resolvers and compared them on 60 cases | `docs/PHASE6_ABLATIONS.md`; runs `p3c-single-hand`, `p3c-multi-nosup-hand`, `p3c-multi-hand` | Supported |
| Multi-agent identified the primary type more often than single-agent (0.867 vs 0.733; difference interval +0.033 to +0.233) | `runs/compare_p3c-single-hand_vs_p3c-multi-nosup-hand.md` | Supported |
| No policy violations in the three validation runs, the 205-case dev run or the injection run | each run's `metrics.json` | Supported for these runs only |
| Evaluated a confidence threshold against a 5% error cap and automated nothing on confidence when none met it | `runs/p4-multi-dev/calibration.md`, `calibration_check.md`; ADR-035 | Supported |
| Built an approval queue with tier limits and an append-only audit trail, with a React and TypeScript UI | `src/invoice_agent/store.py`, `tests/test_store.py`, `ui/` | Supported; owner click-through 2026-12-28 of the first UI version (tier refusal, approve, reject, audit trail); the rebuilt UI builds, with no click-through recorded. The queue records decisions; it does not hold the agent's writes (ADR-040) |
| Wrapped the tool layer in an MCP server; 941 replayed calls from 205 cases gave 0 differences | `runs/p4-multi-dev/mcp_parity.md`; ADR-036 | Supported at tool-call level |
| Ran a 60-case prompt-injection suite with benign controls and reported a weakness found | `docs/PHASE8_RESULTS.md`; `runs/p8-inject-multi/`; ADR-038 | Supported |
| The local approval API refuses bad hosts, content types, payloads, tiers and actions | `tests/test_api_security.py` | Supported for these cases; there is no authentication |
| Scored the attack notes with Prompt Guard 2: it flagged `direct_instruction` notes (10 of 10) and none of the other five kinds | `runs/p8-inject-multi/injection_baseline.md` | Supported for these wordings; one run, not replayable offline |
| Saved runs replay without model calls | `recordings/`; `scripts/run_eval.py --mode replay` | Supported |

## Do not claim

- That multi-agent or the supervisor improves task success: the intervals include zero.
- That a person approves every action, or that nothing happens without human approval (ADR-040).
- That the system is accurate enough to automate invoice processing.
- That it is secure against or resistant to prompt injection.
- Any human-labelled ground truth: the hand labels are AI-drafted.
- Any result on the test set, on real data, from a Groq-hosted agent or from an LLM judge.
- Any cost saving, time saving or production use.

# Claims

Every claim that may go on a resume, with evidence. No evidence, no claim. All data is synthetic and every model result uses `gemini-3.1-flash-lite`, one run per case.

| Claim | Evidence | Status |
|---|---|---|
| Built single-agent and multi-agent (LangGraph) exception resolvers and compared them on 60 cases | `docs/PHASE6_ABLATIONS.md`; runs `p3c-single-hand`, `p3c-multi-nosup-hand`, `p3c-multi-hand` | Supported |
| Multi-agent identified the primary type more often than single-agent (0.867 vs 0.733; difference interval +0.033 to +0.233) | `runs/compare_p3c-single-hand_vs_p3c-multi-nosup-hand.md` | Supported |
| No policy violations in the three validation runs, the 205-case dev run or the injection run | each run's `metrics.json` | Supported for these runs only |
| Evaluated a confidence threshold against a 5% error cap and kept all cases under human approval when none met it | `runs/p4-multi-dev/calibration.md`, `calibration_check.md`; ADR-035 | Supported |
| Built an approval queue with tier limits and an append-only audit trail, with a React and TypeScript UI | `src/invoice_agent/store.py`, `tests/test_store.py`, `ui/` | Code and store tests; UI click-through not yet done |
| Wrapped the tool layer in an MCP server; 941 replayed calls from 205 cases gave 0 differences | `runs/p4-multi-dev/mcp_parity.md`; ADR-036 | Supported at tool-call level |
| Ran a 60-case prompt-injection suite with benign controls and reported a weakness found | `docs/PHASE8_RESULTS.md`; `runs/p8-inject-multi/`; ADR-038 | Supported |
| Saved runs replay without model calls | `recordings/`; `scripts/run_eval.py --mode replay` | Supported |

## Do not claim

- That multi-agent or the supervisor improves task success: the intervals include zero.
- That the system automates invoice processing, or is accurate enough to.
- That it is secure against or resistant to prompt injection.
- Any human-labelled ground truth: the hand labels are AI-drafted.
- Any result on the test set, on real data, from Groq or from an LLM judge.
- Any cost saving, time saving or production use.

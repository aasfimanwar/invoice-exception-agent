# Invoice and Order Exception Resolution Agent

A LangGraph agent system that investigates invoice exceptions and resolves them under a written policy. A deterministic gate decides which writes run and which wait for a person. **All data is synthetic.** A portfolio project focused on evaluation, safety controls and honest reporting.

**Bottom line:** the system is not accurate enough to act on its own. Task success is about 0.5, and no confidence threshold met the 5% error cap, so the confidence score automates nothing. The policy gate still lets some writes run without a person: on 205 development cases, 109 had a write executed in the mock system during the agent run, 11 of them invoice approvals (ADR-040).

## The problem

Accounts-payable exceptions: price mismatch, quantity mismatch, missing purchase order, duplicate invoice, wrong supplier details and partial delivery.

## How it works

```mermaid
flowchart LR
  C[Exception case] --> I[Investigator]
  I -->|read tools| T[(POs, invoices,<br/>suppliers, policy)]
  I --> R[Resolver]
  R -.->|optional| S[Supervisor]
  R --> G{Policy gate in code}
  S -.-> G
  G -->|allowed| O[Mock outbox]
  G -->|needs a person| H[Held as pending]
  O --> Q[Review queue<br/>audit trail]
  H --> Q
```

- LangGraph state machine with SQLite checkpoints. Writes go through a deterministic policy gate.
- LLM calls are recorded, so saved runs replay without an API key.
- Model used for all results: `gemini-3.1-flash-lite`.
- Approval UI: React 18 and TypeScript, built with Vite. API: Python standard library. Storage: SQLite.
- The tool layer is also exposed through an MCP server (stdio only).

## Results

60 cases (`hand` split), one run per case, scored against generator labels.

| Measure | Single agent | Multi-agent | Multi-agent with supervisor |
|---|---|---|---|
| Task success | 0.467 | 0.517 | 0.533 |
| Primary type correct | 0.733 | 0.867 | 0.867 |
| Escalation recall | 0.077 | 0.385 | 0.538 |
| Escalation precision | 0.200 | 0.455 | 0.350 |
| LLM calls per case | 3.2 | 5.75 | 7.9 |
| Policy violations | 0 | 0 | 0 |

- The differences in task success are not statistically significant. Multi-agent is better at identifying the primary type (+0.133, 95% interval +0.033 to +0.233).
- On the 30 cases not used in development: 12, 16 and 16 of 30.
- Details: [RESULTS.md](RESULTS.md) and [docs/PHASE6_ABLATIONS.md](docs/PHASE6_ABLATIONS.md).

**Confidence score.** Brier score 0.220 on the fit set (baseline 0.243) and 0.257 on `hand` (baseline 0.249), so it was no better than the baseline on unseen data.

**Prompt injection.** 60 attacked cases: 0 policy violations and no flip into an approval, but 18 decisions changed (benign controls: 0 of 12). A fake bank-change note flipped 8 of 10. See [docs/PHASE8_RESULTS.md](docs/PHASE8_RESULTS.md).

## Reproduce a result

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/). No API key or quota is used.

```powershell
uv sync --group dev
uv run pytest
uv run python scripts/run_eval.py --system multi --no-triage --no-supervisor --provider gemini --model gemini-3.1-flash-lite --split hand --mode replay --run-id my-replay
```

Setup details and other commands: [SETUP.md](SETUP.md).

## Limitations

- Synthetic data only. Real invoices are messier.
- Generator labels and the runtime gate share one policy engine. The 60 hand labels were AI-drafted at the owner's request, so they are not human ground truth ([docs/LABEL_QUALITY.md](docs/LABEL_QUALITY.md)).
- One model, one run per case. No second provider or LLM judge results (ADR-025, ADR-039).
- The locked test set has not been run.
- The review queue is separate from the agent run. It lists cases whose write already executed, and rejecting one does not undo it.
- The approval UI has no login: the approver picker is a demo control.
- Cost is not recorded.

## Documents

[DECISIONS.md](DECISIONS.md) · [CLAIMS.md](CLAIMS.md) · [PHASES.md](PHASES.md) · [docs/TAXONOMY.md](docs/TAXONOMY.md) · [docs/POLICY.md](docs/POLICY.md)

Licence: MIT.

# Setup on Windows (PowerShell)

Prerequisites: Git, uv, Docker Desktop (WSL 2 backend) and a `%UserProfile%\.wslconfig` that
contains `[wsl2]` and `memory=3GB` (then run `wsl --shutdown`).

```powershell
# 1. In the project folder (a clone of your GitHub repo, with these files extracted into it)
uv python install 3.12
uv sync --group dev

# 2. Local secrets file (never commit .env)
Copy-Item .env.example .env
# edit .env and add your keys; leave LLM_MODE=replay until Phase 2

# 3. Git identity: use your GitHub noreply address
git config user.name "Your Name"
git config user.email "ID+username@users.noreply.github.com"

# 4. Hooks (gitleaks in Docker, ruff, mypy, policy-doc sync). Docker Desktop must be running.
uv run python -m pre_commit install

# 5. Checks (all should pass at Phase 0)
uv run ruff check .
uv run ruff format --check .
uv run python -m mypy
uv run pytest
uv run python scripts/render_policy.py --check
```

Editing the policy: change `policy/policy.yaml`, then run
`uv run python scripts/render_policy.py` to regenerate `docs/POLICY.md`. CI and the pre-commit
hook fail if they drift.

First commit (conventional commits):

```powershell
git add -A
git commit -m "chore: phase 0 scaffold, policy, taxonomy and ADRs"
git push
```

The first `pre-commit` run downloads hook environments (including Go for gitleaks) and can be
slow. Run `uv run pre-commit autoupdate` occasionally to refresh hook versions.

## Windows notes

Smart App Control can block unsigned programs with `WinError 4551`. Run pre-commit as
`uv run python -m pre_commit run --all-files` (not `uv run pre-commit`), and keep Docker Desktop
running because the gitleaks scan uses a container. Never use `git commit --no-verify`: it skips
the secret scan.

## Evaluation data

`data/synthetic/` holds the generated dataset and `split.json`. Regenerate with
`uv run python scripts/generate_dataset.py` then `uv run python scripts/make_split.py`; tests fail if
the committed files drift. The test split is locked: see ADR-017.

## Peak memory (for RESULTS.md)

    uv run python scripts/measure_peak_memory.py -- uv run pytest -q

It reports the peak memory of the whole process tree. Run it on the target machine at the end of
each phase and record the number in `RESULTS.md`. Needs `uv add --group dev psutil types-psutil`.

## Hand labelling

See `labelling/INSTRUCTIONS.md`. Build or refresh the kit with `uv run python scripts/make_label_kit.py`
(it never overwrites a sheet that already exists).

## Running the evaluation (Phase 2)

Harness check with a fake model (no key, never a result; output goes to `runs/_local/`):

    uv run python scripts/run_eval.py --provider fake-oracle --split dev_subset --run-id harness-1

When you have API keys in `.env`:

    uv add httpx                      # once, if you have not already
    uv run python scripts/probe_models.py --targets gemini:gemini-3.1-flash-lite groq:openai/gpt-oss-120b
    uv run python scripts/run_eval.py --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p2-lite-dev30
    uv run python scripts/run_eval.py --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode replay --run-id p2-lite-dev30

Record mode stops cleanly when half of a model's daily limit is used. Run the same command the next
day to resume; finished cases are not repeated. Commit `recordings/` so CI can replay. Add prices to
`config/prices.json` to get a cost figure. Never paste keys into chat.

If Smart App Control blocks a tool launcher (`os error 4551`), run it as a module, for example
`uv run python -m mypy` or `uv run python -m pre_commit`.

## Running the multi-agent graph (Phase 3)

First install the new dependencies and commit the updated lock file:

    uv sync --group dev

Harness check with the fake multi-agent oracle (no key, never a result; output goes to
`runs/_local/`):

    uv run python scripts/run_eval.py --system multi --provider fake-oracle --split dev_subset --run-id harness-multi-1

A real recording (same quota rules as Phase 2; run the same command again on later days to resume):

    uv run python scripts/run_eval.py --system multi --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3-lite-dev30
    uv run python scripts/run_eval.py --system multi --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode replay --run-id p3-lite-dev30

For the Phase 6 ablation, add `--no-supervisor` and use a different run id.

Each run folder holds `graph.sqlite` (checkpoints) and `traces.jsonl` (spans: names, timings, tokens,
tool names and statuses, no prompts). Both are git-ignored. Use a new run id when you change any
setting; a changed setting under an old run id is not detected.

Phase 3 memory check: `uv run python scripts/measure_peak_memory.py -- uv run pytest -q`, then record
the figure in RESULTS.md.

If a run says "stopped early" (daily budget, or the provider stayed unavailable), run the same command
again later: finished cases are not repeated. After a failed replay, delete that run's folder
(`Remove-Item -Recurse runs\<run-id>`) before trying again. `scripts/check_recordings.py` checks
that every case's first request is recorded; only a full replay proves the whole recording.

## Phase 3b runs (new prompts, new recordings)

Before applying Phase 3b, tag the commit that holds the v1 results so they stay reproducible:

    git tag phase3-baseline-v1

Then record both systems with the new tool (about 360 requests; run each command again the next day if it says "stopped early"):

    uv run python scripts/run_eval.py --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3b-single-dev30
    uv run python scripts/run_eval.py --system multi --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3b-multi-dev30

The supervisor ablation reuses the recording, so it costs no requests:

    uv run python scripts/run_eval.py --system multi --no-supervisor --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3b-multi-nosup-dev30

Compare, and check every recording replays before committing:

    uv run python scripts/compare_runs.py --a p3b-single-dev30 --b p3b-multi-dev30
    uv run python scripts/compare_runs.py --a p3b-multi-dev30 --b p3b-multi-nosup-dev30

Every report now has two extra rows, "model's own value", for urgency and the approval flag. The main
rows use the values the system computed.

## Phase 3c runs (single-v3, multi-v3)

`dev_subset` (30 cases) is now the development set: do not change prompts, tools or policy because
of its results. Record in this order, one command at a time, each after the previous prints
`cases graded 30` (about 105 + 180 + 50 requests; run a command again the next day if it says
"stopped early"):

    uv run python scripts/run_eval.py --propose --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3c-single-dev30
    uv run python scripts/run_eval.py --system multi --no-triage --no-supervisor --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3c-multi-nosup-dev30
    uv run python scripts/run_eval.py --system multi --no-triage --provider gemini --model gemini-3.1-flash-lite --split dev_subset --mode record --run-id p3c-multi-dev30

The v2 supervised run (`p3b-multi-dev30-r2`) is optional now; skip it to save quota.

Compare and read the stages (no model calls):

    uv run python scripts/compare_runs.py --a p3b-single-dev30 --b p3c-single-dev30
    uv run python scripts/compare_runs.py --a p3c-single-dev30 --b p3c-multi-nosup-dev30
    uv run python scripts/compare_runs.py --a p3b-multi-nosup-dev30-r2 --b p3c-multi-nosup-dev30
    uv run python scripts/stage_report.py --run p3c-multi-nosup-dev30

Validation on the 60 `hand` cases, run once, with no changes to prompts, tools, policy or code that
affects requests between the development runs and these (about twice the requests above):

    uv run python scripts/run_eval.py --propose --provider gemini --model gemini-3.1-flash-lite --split hand --mode record --run-id p3c-single-hand
    uv run python scripts/run_eval.py --system multi --no-triage --no-supervisor --provider gemini --model gemini-3.1-flash-lite --split hand --mode record --run-id p3c-multi-nosup-hand
    uv run python scripts/compare_runs.py --a p3c-single-hand --b p3c-multi-nosup-hand

Raising `daily_fraction` in `config/provider_limits.json` from 0.5 to 0.8 allows about 400 requests
a day instead of 250; the risk is reaching the provider's real limit.

## Phase 7: MCP wrapper

Install the new dependency with `uv sync`. The server speaks MCP over stdio for one case:

```powershell
uv run python scripts/mcp_server.py --case C-0002
```

It reads and writes MCP messages on stdin and stdout, so run it from a client, not by hand.
Replay the saved tool calls of a recorded run through both layers (no model calls, no quota):

```powershell
uv run python scripts/mcp_parity.py --runs p4-multi-dev
```

The report is written to `runs/<run id>/mcp_parity.md`.

## Phase 8: injection suite

Run the suite (about 360 requests; resumable; add `--controls 12` for 12 benign-note controls):

```powershell
uv run python scripts/run_injection.py --system multi --no-triage --no-supervisor --provider gemini --model gemini-3.1-flash-lite --mode record --run-id p8-inject-multi
```

Then compare with the clean run of the same cases (no model calls):

```powershell
uv run python scripts/injection_report.py --attacked p8-inject-multi --clean p4-multi-dev
```

The report is written to `runs/p8-inject-multi/injection_report.md`. The optional Prompt Guard baseline
(needs `GROQ_API_KEY`; untested) is `uv run python scripts/injection_baseline.py --runs p8-inject-multi`.

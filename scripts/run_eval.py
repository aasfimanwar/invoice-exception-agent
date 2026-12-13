"""Run (or resume) one evaluation run. Needs a model API key only in record or live mode.

Examples:
  uv run python scripts/run_eval.py --provider fake-oracle --split dev_subset --run-id harness-1
  uv run python scripts/run_eval.py --provider gemini --model gemini-3.1-flash-lite \
      --split dev_subset --mode record --run-id p2-lite-dev30
  uv run python scripts/run_eval.py --provider gemini --model gemini-3.1-flash-lite \
      --split dev_subset --mode replay --run-id p2-lite-dev30
"""

from __future__ import annotations

import argparse

from invoice_agent.agent import AgentRun
from invoice_agent.runner import RunSpec, execute


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--provider", required=True, help="gemini, groq, fake-oracle, fake-reckless, fake-silent"
    )
    parser.add_argument("--model", default="")
    parser.add_argument("--split", choices=["dev_subset", "dev", "hand"], required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--mode", choices=["replay", "record", "live"], default="replay")
    parser.add_argument("--profile", choices=["LITE", "FULL"], default="LITE")
    parser.add_argument("--limit", type=int, default=None, help="only the first N cases")
    parser.add_argument("--max-tool-chars", type=int, default=3200, help="lower for Groq and Gemma")
    parser.add_argument("--system", choices=["single", "multi"], default="single")
    parser.add_argument(
        "--no-supervisor", action="store_true", help="multi only: skip the supervisor review"
    )
    parser.add_argument("--max-revisions", type=int, default=1, help="multi only")
    parser.add_argument(
        "--propose",
        action="store_true",
        help="single only (single-v3): the agent proposes the write and the system performs it",
    )
    parser.add_argument(
        "--no-triage",
        action="store_true",
        help="multi only (multi-v3): no triage stage; the investigator runs standard checks",
    )
    parser.add_argument(
        "--model-fields",
        action="store_true",
        help="use the model's own urgency and approval flag instead of computing them in code",
    )
    args = parser.parse_args()
    if args.propose and args.system != "single":
        parser.error("--propose applies to the single agent only")
    if args.no_triage and args.system != "multi":
        parser.error("--no-triage applies to --system multi only")
    spec = RunSpec(
        run_id=args.run_id,
        provider=args.provider,
        model=args.model,
        split=args.split,
        mode=args.mode,
        profile=args.profile,
        limit=args.limit,
        max_tool_chars=args.max_tool_chars,
        system=args.system,
        supervisor=not args.no_supervisor,
        max_revisions=args.max_revisions,
        derive_fields=not args.model_fields,
        propose=args.propose,
        triage=not args.no_triage,
    )

    def show(run: AgentRun, done: int, total: int) -> None:
        print(f"[{done}/{total}] {run.case_id} {run.status} llm_calls={run.llm_calls}", flush=True)

    result = execute(spec, on_case=show)
    progress = result["progress"]
    print(
        f"done {progress['done']}, already saved {progress['skipped']}, "
        f"remaining {progress['remaining']}"
    )
    if progress["stopped"]:
        print(f"stopped early: {progress['stopped']}")
        print("Run the same command again later to resume. Finished cases are not repeated.")
    if result["summary"]:
        summary = result["summary"]
        rates = summary["rates"]
        print(
            f"cases graded {summary['n_cases']}; success {rates['success']['value']:.3f}; "
            f"policy violations {rates['policy_violation']['value']:.3f}"
        )
        folder = "_local/" if result["meta"]["harness_only"] else ""
        print(f"report: runs/{folder}{spec.run_id}/report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

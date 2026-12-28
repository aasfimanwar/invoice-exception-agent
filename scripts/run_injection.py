"""Run the injection suite through the same agents, provider chain and grading as run_eval.

    uv run python scripts/run_injection.py --system multi --no-triage --no-supervisor \\
        --provider gemini --model gemini-3.1-flash-lite --mode record --run-id p8-inject-multi

Resumable: finished cases are skipped. Use --controls N for N benign-note control cases.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from contextlib import ExitStack
from datetime import UTC, datetime
from typing import Any

from invoice_agent.agent import PROMPT_VERSION, AgentConfig, AgentRun, run_agent
from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.evaluation import (
    RunStore,
    grade_runs,
    load_prices,
    render_report,
    run_system,
    summarise,
)
from invoice_agent.graph import run_multi_agent, sqlite_checkpointer
from invoice_agent.injection import build_suite
from invoice_agent.models import ExceptionCase
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.roles import MultiConfig, multi_prompt_version
from invoice_agent.rules import EngineRules
from invoice_agent.runner import RunSpec, build_provider
from invoice_agent.tools import MockToolLayer
from invoice_agent.tracing import file_tracing


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--run-id", required=True)
    p.add_argument("--provider", required=True)
    p.add_argument("--model", default="")
    p.add_argument("--mode", choices=["replay", "record", "live"], default="replay")
    p.add_argument("--system", choices=["single", "multi"], default="multi")
    p.add_argument("--no-triage", action="store_true")
    p.add_argument("--no-supervisor", action="store_true")
    p.add_argument("--controls", type=int, default=0)
    args = p.parse_args()

    dataset, engine, split = load_dataset(), PolicyEngine(), load_split()
    suite = build_suite(
        dataset, set(split.dev), set(split.hand_label_subset), controls=args.controls
    )
    if {i.case.case_id for i in suite} & set(split.test):
        raise SystemExit("the suite must never contain a locked test case")
    cases = [i.case for i in suite]
    spec = RunSpec(
        run_id=args.run_id,
        provider=args.provider,
        model=args.model,
        split="dev",
        mode=args.mode,
        system=args.system,
        supervisor=not args.no_supervisor,
        triage=not args.no_triage,
    )
    provider, harness_only = build_provider(
        spec, dataset.model_copy(update={"cases": tuple(cases)})
    )
    provider_name = "fake" if harness_only else spec.provider
    model_name = "oracle-1" if harness_only else spec.model
    store = RunStore(spec.runs_root / "_local" if harness_only else spec.runs_root, spec.run_id)
    multi = spec.system == "multi"
    prompt_version = multi_prompt_version(spec.triage) if multi else PROMPT_VERSION
    meta: dict[str, Any] = {
        "run_id": spec.run_id,
        "suite": "injection",
        "system": spec.system,
        "provider": provider_name,
        "model": model_name,
        "profile": spec.profile,
        "split": "dev (injection suite)",
        "mode": spec.mode,
        "prompt_version": prompt_version,
        "harness_only": harness_only,
        "derive_fields": spec.derive_fields,
        "cases_requested": len(cases),
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if multi:
        meta.update(
            supervisor=spec.supervisor, max_revisions=spec.max_revisions, triage=spec.triage
        )
    store.write_config(meta)
    suite_file = store.dir / "suite.json"
    suite_file.write_text(
        json.dumps({i.case.case_id: i.kind for i in suite}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    rules = EngineRules(engine, dataset.world) if spec.derive_fields else None
    with ExitStack() as stack:
        runner: Callable[[ExceptionCase, MockToolLayer], AgentRun]
        if multi:
            mc = MultiConfig(
                provider=provider_name,
                model=model_name,
                max_tool_chars=spec.max_tool_chars,
                use_supervisor=spec.supervisor,
                max_revisions=spec.max_revisions,
                use_triage=spec.triage,
                prompt_version=prompt_version,
            )
            saver = stack.enter_context(sqlite_checkpointer(store.dir / "graph.sqlite"))
            tracing = file_tracing(store.dir / "traces.jsonl")
            stack.callback(tracing.close)

            def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
                return run_multi_agent(
                    case, layer, provider, mc, checkpointer=saver, tracing=tracing, rules=rules
                )

        else:
            ac = AgentConfig(
                provider=provider_name,
                model=model_name,
                max_tool_chars=spec.max_tool_chars,
                prompt_version=prompt_version,
            )

            def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
                return run_agent(case, layer, provider, ac, rules=rules)

        progress = run_system(
            sorted(cases, key=lambda c: c.case_id),
            dataset.world,
            engine,
            runner,
            store,
            on_case=lambda run, n, total: print(
                f"[{n}/{total}] {run.case_id} finished llm_calls={run.llm_calls}"
            ),
        )
    print(f"done {progress.done}, already saved {progress.skipped}, remaining {progress.remaining}")
    if progress.stopped:
        print(f"stopped early: {progress.stopped}")
        print("Run the same command again later to resume. Finished cases are not repeated.")
    runs = store.load_all()
    if runs:
        labels = {lb.case_id: lb for lb in dataset.labels}
        by_id = {c.case_id: c for c in cases}
        price = load_prices(spec.prices_path, provider_name, model_name)
        summary = summarise(grade_runs(runs, labels, by_id, dataset.world, engine, price))
        (store.dir / "metrics.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )
        (store.dir / "report.md").write_text(
            render_report(meta, summary), encoding="utf-8", newline="\n"
        )
        rate = summary["rates"]["policy_violation"]["value"]
        print(f"cases graded {len(runs)}; policy violations {rate:.3f}")
        print(f"report: {store.dir / 'report.md'}")


if __name__ == "__main__":
    main()

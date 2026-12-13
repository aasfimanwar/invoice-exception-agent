"""Build the provider chain and execute one resumable evaluation run (ADR-021, ADR-023)."""

from __future__ import annotations

import json
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from invoice_agent.agent import (
    PROMPT_VERSION,
    PROPOSE_PROMPT_VERSION,
    AgentConfig,
    AgentRun,
    run_agent,
)
from invoice_agent.evalset import SplitName, load_dataset, load_split, select
from invoice_agent.evaluation import (
    RunProgress,
    RunStore,
    grade_runs,
    load_prices,
    render_report,
    run_system,
    summarise,
)
from invoice_agent.fakes import MultiOracleProvider, OracleMode, OracleProvider
from invoice_agent.graph import run_multi_agent, sqlite_checkpointer
from invoice_agent.limits import BudgetGuard, MeteredProvider, UsageLog, load_limits
from invoice_agent.llm import Mode, Provider, RecordReplayProvider, RetryingProvider
from invoice_agent.models import Dataset, ExceptionCase
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.providers import load_env_file, make_provider
from invoice_agent.roles import MultiConfig, multi_prompt_version
from invoice_agent.rules import EngineRules
from invoice_agent.tools import MockToolLayer
from invoice_agent.tracing import file_tracing

FAKES: dict[str, OracleMode] = {
    "fake-oracle": "perfect",
    "fake-reckless": "reckless_approver",
    "fake-silent": "silent",
}


@dataclass(frozen=True)
class RunSpec:
    run_id: str
    provider: str
    model: str
    split: SplitName
    mode: Mode = "replay"
    profile: str = "LITE"
    limit: int | None = None
    max_tool_chars: int = 3200
    system: Literal["single", "multi"] = "single"
    supervisor: bool = True  # multi only: the verifier switch for the Phase 6 ablation
    max_revisions: int = 1
    derive_fields: bool = True  # urgency and approval flag computed in code (ADR-029)
    propose: bool = False  # single only: single-v3, the agent proposes and the system writes
    triage: bool = True  # multi only: False selects multi-v3 (no triage, standard checks)
    runs_root: Path = REPO_ROOT / "runs"
    recordings_dir: Path = REPO_ROOT / "recordings"
    usage_log: Path = REPO_ROOT / "runs" / "usage.jsonl"
    env_file: Path = REPO_ROOT / ".env"
    prices_path: Path = REPO_ROOT / "config" / "prices.json"


def build_provider(spec: RunSpec, dataset: Dataset) -> tuple[Provider, bool]:
    """Return (provider, harness_only). Fakes bypass record/replay and are flagged."""
    if spec.provider in FAKES:
        if spec.system == "multi":
            return MultiOracleProvider(dataset, FAKES[spec.provider]), True
        return OracleProvider(dataset, FAKES[spec.provider]), True
    if spec.mode == "replay":
        return RecordReplayProvider("replay", spec.recordings_dir), False
    env = load_env_file(spec.env_file)
    log = UsageLog(spec.usage_log)
    guard = BudgetGuard(load_limits(), log)
    metered = MeteredProvider(make_provider(spec.provider, env), guard, log)
    return RecordReplayProvider(spec.mode, spec.recordings_dir, RetryingProvider(metered)), False


def execute(
    spec: RunSpec,
    *,
    dataset: Dataset | None = None,
    engine: PolicyEngine | None = None,
    on_case: Callable[[AgentRun, int, int], None] | None = None,
) -> dict[str, Any]:
    dataset = dataset if dataset is not None else load_dataset()
    engine = engine if engine is not None else PolicyEngine()
    view = select(dataset, load_split(), spec.split)
    cases = sorted(view.cases, key=lambda c: c.case_id)
    if spec.limit is not None:
        cases = cases[: spec.limit]
    provider, harness_only = build_provider(spec, dataset)
    provider_name = "fake" if harness_only else spec.provider
    model_name = "oracle-1" if harness_only else spec.model
    root = spec.runs_root / "_local" if harness_only else spec.runs_root
    store = RunStore(root, spec.run_id)
    manifest_path = REPO_ROOT / "data" / "synthetic" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    multi = spec.system == "multi"
    if multi and spec.propose:
        raise ValueError("propose applies to the single agent only")
    if not multi and not spec.triage:
        raise ValueError("a run without triage applies to the multi-agent system only")
    prompt_version = (
        multi_prompt_version(spec.triage)
        if multi
        else (PROPOSE_PROMPT_VERSION if spec.propose else PROMPT_VERSION)
    )
    meta: dict[str, Any] = {
        "run_id": spec.run_id,
        "system": spec.system,
        "provider": provider_name,
        "model": model_name,
        "profile": spec.profile,
        "split": spec.split,
        "mode": spec.mode,
        "prompt_version": prompt_version,
        "harness_only": harness_only,
        "derive_fields": spec.derive_fields,
        "dataset_sha256": manifest["sha256"],
        "cases_requested": len(cases),
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if multi:
        meta["supervisor"] = spec.supervisor
        meta["max_revisions"] = spec.max_revisions
        meta["triage"] = spec.triage
    else:
        meta["propose_only"] = spec.propose
    store.write_config(meta)
    rules = EngineRules(engine, dataset.world) if spec.derive_fields else None
    with ExitStack() as stack:
        runner: Callable[[ExceptionCase, MockToolLayer], AgentRun]
        if multi:
            multi_config = MultiConfig(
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
                    case,
                    layer,
                    provider,
                    multi_config,
                    checkpointer=saver,
                    tracing=tracing,
                    rules=rules,
                )

        else:
            config = AgentConfig(
                provider=provider_name,
                model=model_name,
                max_tool_chars=spec.max_tool_chars,
                propose_only=spec.propose,
                prompt_version=prompt_version,
            )

            def runner(case: ExceptionCase, layer: MockToolLayer) -> AgentRun:
                return run_agent(case, layer, provider, config, rules=rules)

        progress: RunProgress = run_system(
            cases, dataset.world, engine, runner, store, on_case=on_case
        )
    runs = store.load_all()
    result: dict[str, Any] = {"meta": meta, "progress": progress.model_dump(), "summary": None}
    if runs:
        price = load_prices(spec.prices_path, provider_name, model_name)
        labels = {lb.case_id: lb for lb in dataset.labels}
        by_id = {c.case_id: c for c in dataset.cases}
        summary = summarise(grade_runs(runs, labels, by_id, dataset.world, engine, price))
        meta["model_versions"] = sorted({v for r in runs for v in r.model_versions})
        metrics = json.dumps(summary, indent=2, sort_keys=True) + "\n"
        (store.dir / "metrics.json").write_text(metrics, encoding="utf-8", newline="\n")
        report = render_report(meta, summary)
        (store.dir / "report.md").write_text(report, encoding="utf-8", newline="\n")
        result["summary"] = summary
    return result

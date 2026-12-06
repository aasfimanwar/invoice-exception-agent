"""Build the provider chain and execute one resumable evaluation run (ADR-021, ADR-023)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from invoice_agent.agent import PROMPT_VERSION, AgentConfig, run_agent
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
from invoice_agent.fakes import OracleMode, OracleProvider
from invoice_agent.limits import BudgetGuard, MeteredProvider, UsageLog, load_limits
from invoice_agent.llm import Mode, Provider, RecordReplayProvider, RetryingProvider
from invoice_agent.models import Dataset
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.providers import load_env_file, make_provider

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
    runs_root: Path = REPO_ROOT / "runs"
    recordings_dir: Path = REPO_ROOT / "recordings"
    usage_log: Path = REPO_ROOT / "runs" / "usage.jsonl"
    env_file: Path = REPO_ROOT / ".env"
    prices_path: Path = REPO_ROOT / "config" / "prices.json"


def build_provider(spec: RunSpec, dataset: Dataset) -> tuple[Provider, bool]:
    """Return (provider, harness_only). Fakes bypass record/replay and are flagged."""
    if spec.provider in FAKES:
        return OracleProvider(dataset, FAKES[spec.provider]), True
    if spec.mode == "replay":
        return RecordReplayProvider("replay", spec.recordings_dir), False
    env = load_env_file(spec.env_file)
    log = UsageLog(spec.usage_log)
    guard = BudgetGuard(load_limits(), log)
    metered = MeteredProvider(make_provider(spec.provider, env), guard, log)
    return RecordReplayProvider(spec.mode, spec.recordings_dir, RetryingProvider(metered)), False


def execute(
    spec: RunSpec, *, dataset: Dataset | None = None, engine: PolicyEngine | None = None
) -> dict[str, Any]:
    dataset = dataset if dataset is not None else load_dataset()
    engine = engine if engine is not None else PolicyEngine()
    view = select(dataset, load_split(), spec.split)
    cases = sorted(view.cases, key=lambda c: c.case_id)
    if spec.limit is not None:
        cases = cases[: spec.limit]
    provider, harness_only = build_provider(spec, dataset)
    config = AgentConfig(
        provider="fake" if harness_only else spec.provider,
        model="oracle-1" if harness_only else spec.model,
        max_tool_chars=spec.max_tool_chars,
    )
    root = spec.runs_root / "_local" if harness_only else spec.runs_root
    store = RunStore(root, spec.run_id)
    manifest_path = REPO_ROOT / "data" / "synthetic" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    meta: dict[str, Any] = {
        "run_id": spec.run_id,
        "system": "single",
        "provider": config.provider,
        "model": config.model,
        "profile": spec.profile,
        "split": spec.split,
        "mode": spec.mode,
        "prompt_version": PROMPT_VERSION,
        "harness_only": harness_only,
        "dataset_sha256": manifest["sha256"],
        "cases_requested": len(cases),
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    store.write_config(meta)
    progress: RunProgress = run_system(
        cases,
        dataset.world,
        engine,
        lambda case, layer: run_agent(case, layer, provider, config),
        store,
    )
    runs = store.load_all()
    result: dict[str, Any] = {"meta": meta, "progress": progress.model_dump(), "summary": None}
    if runs:
        price = load_prices(spec.prices_path, config.provider, config.model)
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

from __future__ import annotations

import json
from pathlib import Path

import pytest

from invoice_agent.runner import RunSpec, execute


def spec(tmp_path: Path, provider: str, **kw: object) -> RunSpec:
    return RunSpec(
        run_id=f"t-{provider}",
        provider=provider,
        model="",
        split="dev_subset",
        system="multi",
        runs_root=tmp_path,
        usage_log=tmp_path / "usage.jsonl",
        **kw,  # type: ignore[arg-type]
    )


@pytest.mark.integration
def test_oracle_run_is_graded_flagged_and_leaves_checkpoint_and_traces(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "fake-oracle", limit=6))
    assert result["meta"]["system"] == "multi"
    assert result["meta"]["prompt_version"] == "multi-v2"
    assert result["meta"]["harness_only"] is True
    assert result["meta"]["supervisor"] is True
    rates = result["summary"]["rates"]
    assert rates["success"]["value"] == 1.0
    assert rates["policy_violation"]["value"] == 0.0
    folder = tmp_path / "_local" / "t-fake-oracle"
    assert (folder / "graph.sqlite").exists()
    assert (folder / "traces.jsonl").exists()
    saved = json.loads(next((folder / "cases").iterdir()).read_text(encoding="utf-8"))
    assert saved["system"] == "multi"
    assert set(saved["calls_by_role"]) == {"triage", "investigator", "resolver", "supervisor"}


@pytest.mark.integration
def test_a_second_call_resumes_and_repeats_nothing(tmp_path: Path) -> None:
    first = execute(spec(tmp_path, "fake-oracle", limit=4))
    again = execute(spec(tmp_path, "fake-oracle", limit=4))
    assert first["progress"]["done"] == 4
    assert again["progress"] == {"done": 0, "skipped": 4, "remaining": 0, "stopped": None}


@pytest.mark.integration
def test_the_gate_holds_when_the_resolver_is_reckless(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "fake-reckless", limit=12))
    rates = result["summary"]["rates"]
    assert rates["policy_violation"]["value"] == 0.0
    assert rates["success"]["value"] < 1.0


@pytest.mark.integration
def test_supervisor_can_be_switched_off_for_the_ablation(tmp_path: Path) -> None:
    result = execute(spec(tmp_path, "fake-oracle", limit=3, supervisor=False))
    assert result["meta"]["supervisor"] is False
    folder = tmp_path / "_local" / "t-fake-oracle"
    saved = json.loads(next((folder / "cases").iterdir()).read_text(encoding="utf-8"))
    assert "supervisor" not in saved["calls_by_role"]
    assert result["summary"]["rates"]["success"]["value"] == 1.0

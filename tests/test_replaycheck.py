from __future__ import annotations

import json
from pathlib import Path

from invoice_agent.evalset import load_dataset
from invoice_agent.fakes import MultiOracleProvider
from invoice_agent.graph import run_multi_agent
from invoice_agent.llm import RecordReplayProvider
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.replaycheck import check_triage_requests
from invoice_agent.roles import MultiConfig
from invoice_agent.tools import MockToolLayer

CONFIG = MultiConfig(provider="gemini", model="m1")


def record(tmp_path: Path, count: int = 2) -> tuple[Path, list]:  # type: ignore[type-arg]
    dataset = load_dataset()
    cases = sorted(dataset.cases, key=lambda c: c.case_id)[:count]
    provider = RecordReplayProvider("record", tmp_path, MultiOracleProvider(dataset, "perfect"))
    for case in cases:
        layer = MockToolLayer(dataset.world, PolicyEngine(), case)
        run_multi_agent(case, layer, provider, CONFIG, sleep=lambda _: None)
    return tmp_path / "gemini__m1.jsonl", cases


def test_a_complete_recording_passes(tmp_path: Path) -> None:
    path, cases = record(tmp_path)
    assert all(c.present for c in check_triage_requests(path, cases, CONFIG))


def test_a_case_that_was_never_recorded_is_named(tmp_path: Path) -> None:
    path, cases = record(tmp_path, 1)
    extra = sorted(load_dataset().cases, key=lambda c: c.case_id)[1]
    results = check_triage_requests(path, [*cases, extra], CONFIG)
    assert [c.present for c in results] == [True, False]
    assert "no triage request recorded" in results[1].note


def test_a_changed_prompt_or_setting_is_explained(tmp_path: Path) -> None:
    path, cases = record(tmp_path, 1)
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["request"]["system"] = row["request"]["system"].replace("TRIAGE", "TRIAGER")
        row["hash"] = "0" * 64
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    result = check_triage_requests(path, cases, CONFIG)[0]
    assert not result.present
    assert "system prompt differs" in result.note

    other = MultiConfig(provider="gemini", model="m1", max_output_tokens=900)
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["request"]["system"] = row["request"]["system"].replace("TRIAGER", "TRIAGE")
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert "max_output_tokens differs" in check_triage_requests(path, cases, other)[0].note

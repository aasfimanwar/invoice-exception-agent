from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

from invoice_agent.evalset import DEFAULT_SPLIT_SEED, SplitDef, load_dataset, load_split
from invoice_agent.labelkit import (
    SHEET_COLUMNS,
    agreement_report,
    cohen_kappa,
    read_sheet,
    render_kit,
    to_hand_labels,
    validate_sheet,
    wilson_interval,
    write_sheet,
)
from invoice_agent.models import Dataset
from invoice_agent.peakmem import measure
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.policy_file import REPO_ROOT


@pytest.fixture(scope="module")
def engine() -> PolicyEngine:
    return PolicyEngine()


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


@pytest.fixture(scope="module")
def split() -> SplitDef:
    return load_split()


@pytest.fixture(scope="module")
def kit(dataset: Dataset, split: SplitDef, engine: PolicyEngine) -> tuple[str, list[str]]:
    return render_kit(dataset, split, engine, DEFAULT_SPLIT_SEED)


def filled_rows(dataset: Dataset, ids: list[str]) -> list[dict[str, str]]:
    by_id = {lb.case_id: lb for lb in dataset.labels}
    return [
        {
            "case_id": i,
            "primary_type": by_id[i].primary_type,
            "expected_action": by_id[i].expected_action,
            "urgency": by_id[i].urgency,
            "requires_human_approval": "yes" if by_id[i].requires_human_approval else "no",
            "notes": "",
        }
        for i in ids
    ]


def test_kit_covers_exactly_the_hand_subset(kit: tuple[str, list[str]], split: SplitDef) -> None:
    pack, ids = kit
    assert sorted(ids) == sorted(split.hand_label_subset)
    assert len(ids) == 60
    assert not set(ids) & set(split.test)
    assert all(f"## Case {i} (" in pack for i in ids)


def test_kit_is_shuffled_and_deterministic(
    kit: tuple[str, list[str]], dataset: Dataset, split: SplitDef, engine: PolicyEngine
) -> None:
    assert kit[1] != sorted(kit[1])
    assert render_kit(dataset, split, engine, DEFAULT_SPLIT_SEED) == kit


def test_evidence_pack_contains_no_generator_labels(kit: tuple[str, list[str]]) -> None:
    pack = kit[0]
    assert not re.findall(r"\b(?:PM|MP|DU|SD|QM|PD|MI)-E?\d\b", pack)
    for leaked in (
        "boundary_case", "secondary_issue", "benign_secondary", "multi_issue", "expected_action",
        "intended_rule", "stratum", "resolving_type", "misleading_system_message",
    ):  # fmt: skip
        assert leaked not in pack


def test_committed_pack_and_sheet_match_the_kit(kit: tuple[str, list[str]]) -> None:
    pack, ids = kit
    folder = REPO_ROOT / "labelling"
    assert (folder / "hand_label_cases.md").read_text(encoding="utf-8") == pack
    rows = read_sheet(folder / "hand_label_sheet.csv")
    assert [r["case_id"] for r in rows] == ids  # labels may be filled in, ids may not move


def test_blank_sheet_validates_with_zero_filled(tmp_path: Path, kit: tuple[str, list[str]]) -> None:
    path = tmp_path / "sheet.csv"
    write_sheet(kit[1], path)
    assert path.read_text(encoding="utf-8").splitlines()[0] == ",".join(SHEET_COLUMNS)
    problems, filled = validate_sheet(read_sheet(path), kit[1])
    assert problems == []
    assert filled == 0


def test_validation_finds_bad_rows(dataset: Dataset, kit: tuple[str, list[str]]) -> None:
    ids = kit[1]
    rows = filled_rows(dataset, ids)
    assert validate_sheet(rows, ids) == ([], 60)
    broken = [dict(r) for r in rows[1:]]  # drops the first id
    broken[0]["expected_action"] = "teleport"
    broken.append(dict(rows[5]))  # duplicate
    broken.append({**rows[6], "case_id": "C-9999"})  # unexpected
    problems, filled = validate_sheet(broken, ids)
    text = " ".join(problems)
    assert f"missing case id {ids[0]}" in text
    assert "duplicate case id" in text
    assert "unexpected case id C-9999" in text
    assert "teleport" in text
    assert filled < 60


def test_perfect_agreement(dataset: Dataset, kit: tuple[str, list[str]]) -> None:
    hand = to_hand_labels(filled_rows(dataset, kit[1]))
    report = agreement_report(hand, dataset.labels)
    assert report.count("60/60 = 1.000") == 4
    assert "None." in report


def test_disagreements_are_listed_and_counted(dataset: Dataset, kit: tuple[str, list[str]]) -> None:
    rows = filled_rows(dataset, kit[1])
    for row in rows[:3]:
        row["expected_action"] = (
            "escalate" if row["expected_action"] != "escalate" else "raise_dispute"
        )
    report = agreement_report(to_hand_labels(rows), dataset.labels)
    assert "57/60 = 0.950" in report
    assert all(row["case_id"] in report for row in rows[:3])
    assert "None." not in report


def test_cohen_kappa_known_values() -> None:
    assert cohen_kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert cohen_kappa([1, 1, 0, 0], [1, 0, 1, 0]) == 0.0
    assert cohen_kappa(["a"] * 4, ["a"] * 4) == 1.0


def test_wilson_interval_known_values() -> None:
    low, high = wilson_interval(60, 60)
    assert low == pytest.approx(0.940, abs=0.001)
    assert high == pytest.approx(1.0, abs=1e-9)
    low, high = wilson_interval(30, 60)
    assert low == pytest.approx(0.3773, abs=0.002)
    assert high == pytest.approx(0.6227, abs=0.002)


def test_peak_memory_tool_sees_a_large_allocation() -> None:
    code = "import time; x = bytearray(80_000_000); time.sleep(0.6)"
    peak, seconds, exit_code = measure([sys.executable, "-c", code])
    assert exit_code == 0
    assert peak >= 70 * 1024 * 1024
    assert seconds >= 0.5


def test_peak_memory_tool_survives_a_process_that_has_just_exited() -> None:
    import psutil

    from invoice_agent.peakmem import tree_rss

    done = psutil.Popen([sys.executable, "-c", "pass"])
    done.wait()
    assert tree_rss(done) == 0  # used to raise NoSuchProcess
    for _ in range(5):  # very short commands used to fail at random
        _, _, exit_code = measure([sys.executable, "-c", "pass"], interval=0.001)
        assert exit_code == 0

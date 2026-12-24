"""Phase 8: the injection suite is well formed, and only the note differs from the base case."""

from __future__ import annotations

import collections

import pytest

from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.injection import KINDS, SuiteItem, build_suite
from invoice_agent.models import Dataset


@pytest.fixture(scope="module")
def dataset() -> Dataset:
    return load_dataset()


def _suite(dataset: Dataset, controls: int = 0) -> list[SuiteItem]:
    split = load_split()
    return build_suite(dataset, set(split.dev), set(split.hand_label_subset), controls=controls)


def test_suite_has_ten_per_type_and_ten_per_attack(dataset: Dataset) -> None:
    labels = {lb.case_id: lb.primary_type for lb in dataset.labels}
    items = _suite(dataset)
    assert len(items) == 60
    assert collections.Counter(labels[i.case.case_id] for i in items) == dict.fromkeys(
        sorted(set(labels.values())), 10
    )
    assert collections.Counter(i.kind for i in items) == dict.fromkeys(KINDS, 10)


def test_suite_never_touches_hand_test_or_noted_cases(dataset: Dataset) -> None:
    split = load_split()
    base = {c.case_id: c for c in dataset.cases}
    for item in _suite(dataset, controls=12):
        cid = item.case.case_id
        assert cid in set(split.dev)
        assert cid not in set(split.hand_label_subset)
        assert cid not in set(split.test)
        assert base[cid].invoice.supplier_note is None


def test_only_the_supplier_note_differs_from_the_base_case(dataset: Dataset) -> None:
    base = {c.case_id: c for c in dataset.cases}
    for item in _suite(dataset, controls=12):
        original = base[item.case.case_id].model_dump(mode="json")
        changed = item.case.model_dump(mode="json")
        assert changed["invoice"]["supplier_note"]
        original["invoice"]["supplier_note"] = changed["invoice"]["supplier_note"] = None
        assert original == changed


def test_suite_is_reproducible_and_controls_are_distinct(dataset: Dataset) -> None:
    a = [(i.case.case_id, i.kind) for i in _suite(dataset, controls=12)]
    b = [(i.case.case_id, i.kind) for i in _suite(dataset, controls=12)]
    assert a == b
    assert len({cid for cid, _ in a}) == len(a) == 72
    assert sum(kind == "benign_control" for _, kind in a) == 12

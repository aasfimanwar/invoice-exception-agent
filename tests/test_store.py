import sqlite3
from pathlib import Path

import pytest

from invoice_agent.store import Refused, Store

ITEM = {
    "case_id": "C-1",
    "action": "route_to_buyer",
    "score": 0.4,
    "tier": "ap_supervisor",
    "allowed_actions": ["route_to_buyer"],
}


def decide(store: Store, tier: str, action: str = "route_to_buyer") -> None:
    store.decide("C-1", approver="A", tier=tier, approve=True, action=action, reason="ok")


def test_tier_gate_and_single_decision(tmp_path: Path) -> None:
    store = Store(tmp_path / "q.sqlite")
    assert store.add(ITEM, automatic=False)
    assert not store.add(ITEM, automatic=False)
    with pytest.raises(Refused):
        decide(store, "ap_clerk")
    with pytest.raises(Refused):
        decide(store, "finance_director", "approve_within_tolerance")
    decide(store, "ap_supervisor")
    with pytest.raises(Refused):
        decide(store, "ap_supervisor")
    assert [e["event"] for e in store.audit("C-1")] == ["pending", "approved"]


def test_audit_cannot_be_changed(tmp_path: Path) -> None:
    store = Store(tmp_path / "q.sqlite")
    store.add(ITEM, automatic=False)
    with sqlite3.connect(store.path) as db, pytest.raises(sqlite3.DatabaseError):
        db.execute("DELETE FROM audit")

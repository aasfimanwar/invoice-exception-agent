"""SQLite approval queue, outbox and append-only audit trail (Phase 5)."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TIERS = ("ap_clerk", "ap_supervisor", "finance_manager", "finance_director")
ACTIONS = (
    "approve_within_tolerance",
    "request_correction",
    "route_to_buyer",
    "raise_dispute",
    "escalate",
)
SCHEMA = """
CREATE TABLE IF NOT EXISTS queue (
    case_id TEXT PRIMARY KEY, status TEXT NOT NULL, item TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (
    case_id TEXT PRIMARY KEY, action TEXT NOT NULL, by_whom TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit (
    seq INTEGER PRIMARY KEY, at TEXT, case_id TEXT, event TEXT, detail TEXT);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit
BEGIN SELECT RAISE(ABORT, 'audit is append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit
BEGIN SELECT RAISE(ABORT, 'audit is append-only'); END;
"""


class Refused(Exception):
    pass


class Store:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _tx(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.path, isolation_level=None)) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                yield db
            except BaseException:
                db.execute("ROLLBACK")
                raise
            db.execute("COMMIT")

    @staticmethod
    def _log(db: sqlite3.Connection, case_id: str, event: str, detail: dict[str, Any]) -> None:
        db.execute(
            "INSERT INTO audit (at, case_id, event, detail) VALUES (?, ?, ?, ?)",
            (datetime.now(UTC).isoformat(), case_id, event, json.dumps(detail)),
        )

    def add(self, item: dict[str, Any], *, automatic: bool) -> bool:
        """Insert once per case. An automatic item goes straight to the outbox."""
        case_id = item["case_id"]
        with self._tx() as db:
            if db.execute("SELECT 1 FROM queue WHERE case_id = ?", (case_id,)).fetchone():
                return False
            status = "automatic" if automatic else "pending"
            db.execute("INSERT INTO queue VALUES (?, ?, ?)", (case_id, status, json.dumps(item)))
            for call in item.get("tool_calls", []):
                self._log(db, case_id, "tool_call", call)
            self._log(db, case_id, status, {"score": item["score"], "action": item["action"]})
            if automatic:
                db.execute("INSERT INTO outbox VALUES (?, ?, 'system')", (case_id, item["action"]))
        return True

    def decide(
        self, case_id: str, *, approver: str, tier: str, approve: bool, action: str, reason: str
    ) -> None:
        with self._tx() as db:
            row = db.execute(
                "SELECT status, item FROM queue WHERE case_id = ?", (case_id,)
            ).fetchone()
            if row is None or row[0] != "pending":
                raise Refused("this case is not waiting for a decision")
            item = json.loads(row[1])
            if not approver.strip() or not reason.strip():
                raise Refused("approver and reason are required")
            if tier not in TIERS or TIERS.index(tier) < TIERS.index(item["tier"]):
                raise Refused(f"needs {item['tier']} or above")
            if approve:
                if action not in ACTIONS or action == "escalate":
                    raise Refused("choose a concrete action to approve")
                if action not in item["allowed_actions"]:
                    raise Refused("the policy gate does not allow this action")
                db.execute("INSERT INTO outbox VALUES (?, ?, ?)", (case_id, action, approver))
            status = "approved" if approve else "rejected"
            db.execute("UPDATE queue SET status = ? WHERE case_id = ?", (status, case_id))
            self._log(
                db,
                case_id,
                status,
                {"approver": approver, "tier": tier, "action": action, "reason": reason},
            )

    def items(self) -> list[dict[str, Any]]:
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute("SELECT status, item FROM queue ORDER BY case_id").fetchall()
        return [{**json.loads(item), "status": status} for status, item in rows]

    def audit(self, case_id: str) -> list[dict[str, Any]]:
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute(
                "SELECT at, event, detail FROM audit WHERE case_id = ? ORDER BY seq", (case_id,)
            ).fetchall()
        return [{"at": a, "event": e, "detail": json.loads(d)} for a, e, d in rows]

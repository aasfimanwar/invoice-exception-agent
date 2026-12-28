"""Security tests for the Phase 5 approval API."""

from __future__ import annotations

import importlib.util
import json
import threading
from collections.abc import Iterator
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.store import Store

GOOD: dict[str, Any] = {
    "case_id": "C-1",
    "approver": "a",
    "tier": "ap_supervisor",
    "approve": True,
    "action": "route_to_buyer",
    "reason": "r",
}
JSON = {"Content-Type": "application/json"}


@pytest.fixture
def api(tmp_path: Path) -> Iterator[tuple[int, Store]]:
    spec = importlib.util.spec_from_file_location(
        "serve_queue", REPO_ROOT / "scripts/serve_queue.py"
    )
    assert spec and spec.loader
    module: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    store = Store(tmp_path / "q.sqlite")
    item = {"case_id": "C-1", "tier": "ap_supervisor", "action": "route_to_buyer", "score": 0.5}
    store.add({**item, "allowed_actions": ["route_to_buyer"]}, automatic=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), module.Handler)
    module.STORE = store
    module.HOSTS = {f"127.0.0.1:{server.server_port}"}
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server.server_port, store
    server.shutdown()
    server.server_close()


def post(port: int, body: object, headers: dict[str, str] = JSON) -> int:
    conn = HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request("POST", "/api/decide", json.dumps(body), headers)
    status = conn.getresponse().status
    conn.close()
    return status


@pytest.mark.parametrize(
    ("body", "headers", "expected"),
    [
        (GOOD, {**JSON, "Host": "evil.example"}, 403),
        (GOOD, {"Content-Type": "text/plain"}, 403),
        ({"case_id": "C-1"}, JSON, 400),
        ([1], JSON, 400),
        ({**GOOD, "approve": "true"}, JSON, 400),
        ({**GOOD, "tier": "ap_clerk"}, JSON, 409),
        ({**GOOD, "tier": "admin"}, JSON, 409),
        ({**GOOD, "action": "raise_dispute"}, JSON, 409),
        ({**GOOD, "reason": " "}, JSON, 409),
    ],
)
def test_refused_requests_change_nothing(
    api: tuple[int, Store], body: object, headers: dict[str, str], expected: int
) -> None:
    port, store = api
    assert post(port, body, headers) == expected
    assert store.items()[0]["status"] == "pending"


def test_a_decision_cannot_be_repeated(api: tuple[int, Store]) -> None:
    port, _ = api
    assert post(port, GOOD) == 200
    assert post(port, GOOD) == 409


def test_no_cross_origin_access(api: tuple[int, Store]) -> None:
    conn = HTTPConnection("127.0.0.1", api[0], timeout=5)
    conn.request("GET", "/api/items", headers={"Origin": "https://evil.example"})
    assert conn.getresponse().getheader("Access-Control-Allow-Origin") is None
    conn.close()

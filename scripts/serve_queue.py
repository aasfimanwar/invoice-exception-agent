"""Local JSON API for the approval UI. Binds to 127.0.0.1 only; no authentication (demo)."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.store import Refused, Store

STORE = Store(REPO_ROOT / "runs" / "_local" / "queue.sqlite")
HOSTS = {"127.0.0.1:8000", "localhost:8000"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: object) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.headers.get("Host") not in HOSTS:
            self._send(403, {"error": "bad host"})
        elif self.path == "/api/items":
            self._send(200, STORE.items())
        elif self.path.startswith("/api/audit/"):
            self._send(200, STORE.audit(self.path.rsplit("/", 1)[1]))
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self) -> None:
        # Requiring JSON forces a preflight for other origins, which is never answered.
        if (
            self.headers.get("Host") not in HOSTS
            or self.headers.get("Content-Type") != "application/json"
            or self.path != "/api/decide"
        ):
            self._send(403, {"error": "refused"})
            return
        try:
            length = max(0, min(int(self.headers.get("Content-Length", "0")), 10_000))
            b = json.loads(self.rfile.read(length))
            if not isinstance(b["approve"], bool):
                raise ValueError("approve must be true or false")
            STORE.decide(
                str(b["case_id"]),
                approver=str(b["approver"]),
                tier=str(b["tier"]),
                approve=b["approve"],
                action=str(b["action"]),
                reason=str(b["reason"]),
            )
        except Refused as exc:
            self._send(409, {"error": str(exc)})
        except (ValueError, KeyError, TypeError):
            self._send(400, {"error": "bad request"})
        else:
            self._send(200, {"ok": True})


if __name__ == "__main__":
    print("API on http://127.0.0.1:8000 (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()

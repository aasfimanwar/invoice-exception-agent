"""Find out why a replay misses: compare each case's triage request with the recording.

The triage request is the first call of every multi-agent case, and it depends only on the case
and the code. If it has no recording, either the code or the data changed since the recording, or
the case was never recorded. This shows which, and where the text first differs.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from invoice_agent.agent import case_message
from invoice_agent.llm import LLMRequest, Message
from invoice_agent.models import ExceptionCase
from invoice_agent.roles import ROLES, MultiConfig


@dataclass(frozen=True)
class CaseCheck:
    case_id: str
    present: bool
    note: str = ""


def triage_request(case: ExceptionCase, config: MultiConfig) -> LLMRequest:
    return LLMRequest(
        provider=config.provider,
        model=config.model,
        system=ROLES["triage"].system,
        messages=(Message(role="user", content="CASE: " + case_message(case)),),
        temperature=0.0,
        max_output_tokens=config.max_output_tokens,
        metadata={"case_id": case.case_id, "role": "triage"},
    )


def _first_difference(a: str, b: str) -> str:
    for index, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            lo = max(index - 30, 0)
            was, now = a[lo : index + 40], b[lo : index + 40]
            return f"first difference at character {index}: recorded {was!r} / now {now!r}"
    return f"one text is a prefix of the other (recorded {len(a)} characters, now {len(b)})"


def _describe_mismatch(recorded: dict[str, Any], now: LLMRequest) -> str:
    for field in ("provider", "model", "temperature", "max_output_tokens", "json_output"):
        if recorded.get(field) != getattr(now, field):
            return f"{field} differs: recorded {recorded.get(field)!r}, now {getattr(now, field)!r}"
    if recorded.get("system") != now.system:
        return "system prompt differs: " + _first_difference(
            str(recorded.get("system")), now.system
        )
    text = str(recorded["messages"][0]["content"])
    return "case text differs: " + _first_difference(text, now.messages[0].content)


def check_triage_requests(
    recording: Path, cases: list[ExceptionCase], config: MultiConfig
) -> list[CaseCheck]:
    hashes: set[str] = set()
    rows: list[dict[str, Any]] = []
    if recording.exists():
        for line in recording.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            hashes.add(row["hash"])
            rows.append(row["request"])
    results = []
    for case in cases:
        request = triage_request(case, config)
        if request.request_hash() in hashes:
            results.append(CaseCheck(case.case_id, True))
            continue
        marker = f'"case_id":"{case.case_id}"'
        candidates = [
            r
            for r in rows
            if len(r.get("messages", [])) == 1
            and str(r["messages"][0]["content"]).startswith("CASE: ")
            and marker in str(r["messages"][0]["content"])
        ]
        if not candidates:
            results.append(CaseCheck(case.case_id, False, "no triage request recorded for it"))
        else:
            results.append(
                CaseCheck(case.case_id, False, _describe_mismatch(candidates[0], request))
            )
    return results

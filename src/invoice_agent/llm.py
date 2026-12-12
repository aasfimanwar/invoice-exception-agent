"""LLM provider interface, record/replay and retries (ADR-004, ADR-005, ADR-021).

A request is hashed over everything that can change the answer: provider, model, system prompt,
messages and decoding parameters. In replay mode (CI) a request with no recording fails with
"re-record required". Metadata (such as the case id) is not part of the hash.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Literal, Protocol

from pydantic import Field

from invoice_agent.models import Frozen

Mode = Literal["replay", "record", "live"]


class LLMError(Exception):
    """Base class for provider failures."""


class TransientLLMError(LLMError):
    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class PermanentLLMError(LLMError):
    pass


class RecordingMiss(LLMError):
    pass


class ProviderUnavailable(Exception):
    """A transient provider failure survived every retry (network down, overloaded, rate limit).

    Not an LLMError on purpose: it must not be caught and graded as a model failure. It stops
    the run, which resumes later without repeating finished work (ADR-028).
    """


class Message(Frozen):
    role: Literal["user", "assistant"]
    content: str


class LLMRequest(Frozen):
    provider: str
    model: str
    system: str
    messages: tuple[Message, ...]
    temperature: float = 0.0
    max_output_tokens: int = 1024
    json_output: bool = True
    metadata: dict[str, str] = Field(default_factory=dict)  # not hashed, not recorded

    def request_hash(self) -> str:
        body = {
            "provider": self.provider,
            "model": self.model,
            "system": self.system,
            "messages": [m.model_dump() for m in self.messages],
            "temperature": self.temperature,
            "max_output_tokens": self.max_output_tokens,
            "json_output": self.json_output,
        }
        text = json.dumps(body, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()


class LLMResponse(Frozen):
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    model_version: str = ""
    latency_ms: int = 0
    finish_reason: str = ""


class Provider(Protocol):
    def complete(self, request: LLMRequest) -> LLMResponse: ...


def estimate_tokens(request: LLMRequest) -> int:
    """Rough size used only for pacing and budgets (about 4 characters per token)."""
    chars = len(request.system) + sum(len(m.content) for m in request.messages)
    return chars // 4 + request.max_output_tokens


class RecordReplayProvider:
    """replay: recordings only. record: reuse or call `inner` and save. live: always call."""

    def __init__(self, mode: Mode, store_dir: Path, inner: Provider | None = None) -> None:
        if mode != "replay" and inner is None:
            raise ValueError(f"mode {mode!r} needs a provider to call")
        self.mode = mode
        self.store_dir = store_dir
        self.inner = inner
        self._cache: dict[Path, dict[str, LLMResponse]] = {}

    def _path(self, request: LLMRequest) -> Path:
        model = re.sub(r"[^A-Za-z0-9._-]+", "_", request.model)
        return self.store_dir / f"{request.provider}__{model}.jsonl"

    def _entries(self, path: Path) -> dict[str, LLMResponse]:
        if path not in self._cache:
            found: dict[str, LLMResponse] = {}
            if path.exists():
                for line in path.read_text(encoding="utf-8").splitlines():
                    row = json.loads(line)
                    found[row["hash"]] = LLMResponse.model_validate(row["response"])
            self._cache[path] = found
        return self._cache[path]

    def complete(self, request: LLMRequest) -> LLMResponse:
        key = request.request_hash()
        entries = self._entries(self._path(request))
        if self.mode != "live" and key in entries:
            return entries[key]
        if self.mode == "replay":
            raise RecordingMiss(
                f"re-record required: no recording for {request.provider}/{request.model} "
                f"request {key[:12]}"
            )
        if self.inner is None:  # unreachable: __init__ guarantees a provider outside replay
            raise ValueError("no provider to call")
        response = self.inner.complete(request)
        if self.mode == "record":
            path = self._path(request)
            path.parent.mkdir(parents=True, exist_ok=True)
            row = {
                "hash": key,
                "request": request.model_dump(exclude={"metadata"}),
                "response": response.model_dump(),
            }
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
            entries[key] = response
        return response


class RetryingProvider:
    """Retry transient failures with exponential backoff, honouring Retry-After."""

    def __init__(
        self,
        inner: Provider,
        *,
        max_attempts: int = 4,
        base_delay: float = 1.0,
        max_delay: float = 30.0,
        sleep: Callable[[float], None] = time.sleep,
        seed: int = 0,
    ) -> None:
        self.inner = inner
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self._sleep = sleep
        self._rng = random.Random(seed)  # noqa: S311 - jitter, not security

    def complete(self, request: LLMRequest) -> LLMResponse:
        attempt = 1
        while True:
            try:
                return self.inner.complete(request)
            except TransientLLMError as exc:
                if attempt >= self.max_attempts:
                    raise
                backoff = min(self.max_delay, self.base_delay * 2 ** (attempt - 1))
                delay = exc.retry_after if exc.retry_after is not None else backoff
                self._sleep(delay + self._rng.uniform(0, 0.25))
                attempt += 1

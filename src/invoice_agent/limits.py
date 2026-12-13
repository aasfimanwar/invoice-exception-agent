"""Free-tier limits, a rolling 24-hour usage log, a budget guard and pacing (ADR-006, ADR-021).

The cap is a fraction of each model's daily limit over any rolling 24 hours, so it stays safe
whatever time each provider resets its day.
"""

from __future__ import annotations

import json
import math
import time
from collections import deque
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path

from invoice_agent.llm import (
    LLMRequest,
    LLMResponse,
    PermanentLLMError,
    Provider,
    estimate_tokens,
)
from invoice_agent.models import Frozen
from invoice_agent.policy_file import REPO_ROOT

LIMITS_PATH = REPO_ROOT / "config" / "provider_limits.json"


class BudgetExceeded(Exception):
    """The rolling daily budget for a model is used up. Stop and resume later."""


class ModelLimits(Frozen):
    provider: str
    model: str
    display: str = ""
    rpm: int
    rpd: int
    tpm: int
    tpd: int | None = None
    id_verified: bool = False


class LimitsConfig(Frozen):
    read_on: str
    daily_fraction: float
    window_hours: int
    models: tuple[ModelLimits, ...]

    def get(self, provider: str, model: str) -> ModelLimits:
        for m in self.models:
            if (m.provider, m.model) == (provider, model):
                return m
        raise KeyError(f"no recorded limits for {provider} / {model}")


def load_limits(path: Path = LIMITS_PATH) -> LimitsConfig:
    raw = json.loads(path.read_text(encoding="utf-8"))
    rule = raw["budget_rule"]
    return LimitsConfig(
        read_on=raw["read_on"],
        daily_fraction=float(rule["daily_fraction"]),
        window_hours=int(rule["window_hours"]),
        models=tuple(ModelLimits.model_validate(m) for m in raw["models"]),
    )


class UsageLog:
    """Append-only JSONL log of live calls: one line per attempt."""

    def __init__(self, path: Path, clock: Callable[[], datetime] | None = None) -> None:
        self.path = path
        self._clock = clock if clock is not None else (lambda: datetime.now(UTC))

    def record(self, provider: str, model: str, input_tokens: int, output_tokens: int) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "ts": self._clock().isoformat(timespec="seconds"),
            "provider": provider,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

    def recent(self, provider: str, model: str, seconds: int = 60) -> list[tuple[float, int]]:
        """(age in seconds, tokens) of this model's calls in the last `seconds` seconds."""
        if not self.path.exists():
            return []
        now = self._clock()
        found: list[tuple[float, int]] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if (row["provider"], row["model"]) != (provider, model):
                continue
            age = (now - datetime.fromisoformat(row["ts"])).total_seconds()
            if 0 <= age <= seconds:
                found.append((age, int(row["input_tokens"]) + int(row["output_tokens"])))
        return found

    def window(self, provider: str, model: str, hours: int = 24) -> tuple[int, int]:
        """Requests and tokens used by this model in the last `hours` hours."""
        if not self.path.exists():
            return 0, 0
        since = self._clock() - timedelta(hours=hours)
        requests = tokens = 0
        for line in self.path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if (row["provider"], row["model"]) != (provider, model):
                continue
            if datetime.fromisoformat(row["ts"]) >= since:
                requests += 1
                tokens += int(row["input_tokens"]) + int(row["output_tokens"])
        return requests, tokens


class BudgetGuard:
    def __init__(self, limits: LimitsConfig, log: UsageLog) -> None:
        self.limits = limits
        self.log = log

    def caps(self, provider: str, model: str) -> tuple[int, int | None]:
        m = self.limits.get(provider, model)
        frac = self.limits.daily_fraction
        tokens = None if m.tpd is None else math.floor(m.tpd * frac + 1e-9)
        return math.floor(m.rpd * frac + 1e-9), tokens

    def check(self, provider: str, model: str, estimated_tokens: int = 0) -> None:
        cap_requests, cap_tokens = self.caps(provider, model)
        used_requests, used_tokens = self.log.window(provider, model, self.limits.window_hours)
        if used_requests + 1 > cap_requests:
            raise BudgetExceeded(
                f"{provider}/{model}: {used_requests} of {cap_requests} requests used in 24h"
            )
        if cap_tokens is not None and used_tokens + estimated_tokens > cap_tokens:
            raise BudgetExceeded(
                f"{provider}/{model}: {used_tokens} of {cap_tokens} tokens used in 24h"
            )


class RateLimiter:
    """Sliding 60-second window for requests and tokens per minute."""

    def __init__(
        self,
        limits: ModelLimits,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.limits = limits
        self._clock = clock
        self._sleep = sleep
        self._events: deque[tuple[float, int]] = deque()

    def seed(self, recent: Sequence[tuple[float, int]]) -> None:
        """Count calls made just before this process started (for example by the previous run).

        The provider enforces its per-minute limit across processes, so two runs started back to
        back must not each assume an empty window."""
        now = self._clock()
        for age, tokens in sorted(recent, reverse=True):
            self._events.append((now - age, tokens))

    def wait(self, estimated_tokens: int) -> None:
        if estimated_tokens > self.limits.tpm:
            raise PermanentLLMError(
                f"request_exceeds_tpm: about {estimated_tokens} tokens against "
                f"{self.limits.tpm} per minute for {self.limits.model}"
            )
        while True:
            now = self._clock()
            while self._events and self._events[0][0] <= now - 60:
                self._events.popleft()
            used = sum(tokens for _, tokens in self._events)
            if len(self._events) < self.limits.rpm and used + estimated_tokens <= self.limits.tpm:
                self._events.append((now, estimated_tokens))
                return
            self._sleep(max(self._events[0][0] + 60 - now, 0.01))


class MeteredProvider:
    """Budget check, pacing and usage logging around a live provider."""

    def __init__(
        self,
        inner: Provider,
        guard: BudgetGuard,
        log: UsageLog,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.inner = inner
        self.guard = guard
        self.log = log
        self._clock = clock
        self._sleep = sleep
        self._limiters: dict[tuple[str, str], RateLimiter] = {}

    def complete(self, request: LLMRequest) -> LLMResponse:
        key = (request.provider, request.model)
        estimate = estimate_tokens(request)
        self.guard.check(request.provider, request.model, estimate)
        if key not in self._limiters:
            limits = self.guard.limits.get(*key)
            limiter = RateLimiter(limits, clock=self._clock, sleep=self._sleep)
            limiter.seed(self.log.recent(request.provider, request.model, 60))
            self._limiters[key] = limiter
        self._limiters[key].wait(estimate)
        try:
            response = self.inner.complete(request)
        except Exception:
            self.log.record(request.provider, request.model, 0, 0)  # the attempt still counts
            raise
        self.log.record(
            request.provider, request.model, response.input_tokens, response.output_tokens
        )
        return response

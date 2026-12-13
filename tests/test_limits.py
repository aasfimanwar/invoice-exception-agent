from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from invoice_agent.limits import (
    BudgetExceeded,
    BudgetGuard,
    LimitsConfig,
    MeteredProvider,
    ModelLimits,
    RateLimiter,
    UsageLog,
    load_limits,
)
from invoice_agent.llm import LLMRequest, LLMResponse, Message, PermanentLLMError

T0 = datetime(2026, 11, 28, 12, 0, 0, tzinfo=UTC)


class Clock:
    def __init__(self, now: datetime) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now


def limits(rpd: int = 10, tpd: int | None = None, rpm: int = 5, tpm: int = 1000) -> LimitsConfig:
    model = ModelLimits(provider="p", model="m", rpm=rpm, rpd=rpd, tpm=tpm, tpd=tpd)
    return LimitsConfig(read_on="x", daily_fraction=0.5, window_hours=24, models=(model,))


def test_committed_limits_load_and_match_the_consoles() -> None:
    config = load_limits()
    assert config.daily_fraction == 0.5
    flash = config.get("gemini", "gemini-3.1-flash-lite")
    assert (flash.rpm, flash.rpd, flash.tpm) == (15, 500, 250000)
    groq = config.get("groq", "openai/gpt-oss-120b")
    assert (groq.rpm, groq.rpd, groq.tpm, groq.tpd) == (30, 1000, 8000, 200000)
    assert config.get("gemini", "gemma-4-31b-it").rpd == 14400
    with pytest.raises(KeyError):
        config.get("gemini", "no-such-model")


def test_usage_log_counts_a_rolling_window(tmp_path: Path) -> None:
    clock = Clock(T0)
    log = UsageLog(tmp_path / "usage.jsonl", clock)
    log.record("p", "m", 10, 5)
    clock.now = T0 + timedelta(hours=23)
    log.record("p", "m", 20, 5)
    log.record("p", "other", 1, 1)
    assert log.window("p", "m") == (2, 40)
    clock.now = T0 + timedelta(hours=25)  # the first call has left the window
    assert log.window("p", "m") == (1, 25)
    assert log.window("p", "unknown") == (0, 0)


def test_budget_guard_stops_at_the_fraction_of_the_daily_limit(tmp_path: Path) -> None:
    log = UsageLog(tmp_path / "usage.jsonl", Clock(T0))
    guard = BudgetGuard(limits(rpd=10), log)
    assert guard.caps("p", "m") == (5, None)
    for _ in range(5):
        guard.check("p", "m")
        log.record("p", "m", 1, 1)
    with pytest.raises(BudgetExceeded, match="5 of 5 requests"):
        guard.check("p", "m")


def test_budget_guard_checks_tokens_when_there_is_a_daily_token_limit(tmp_path: Path) -> None:
    log = UsageLog(tmp_path / "usage.jsonl", Clock(T0))
    guard = BudgetGuard(limits(rpd=1000, tpd=1000), log)
    log.record("p", "m", 400, 50)
    guard.check("p", "m", estimated_tokens=50)  # 450 + 50 = 500, the cap
    with pytest.raises(BudgetExceeded, match="tokens"):
        guard.check("p", "m", estimated_tokens=51)


def make_limiter(rpm: int, tpm: int, now: list[float]) -> RateLimiter:
    def sleep(seconds: float) -> None:
        now[0] += seconds

    model = ModelLimits(provider="p", model="m", rpm=rpm, rpd=100, tpm=tpm)
    return RateLimiter(model, clock=lambda: now[0], sleep=sleep)


def test_rate_limiter_waits_for_the_window_to_clear() -> None:
    now = [0.0]
    limiter = make_limiter(2, 1000, now)
    limiter.wait(10)
    limiter.wait(10)
    assert now[0] == 0.0
    limiter.wait(10)  # the third request in a minute has to wait
    assert now[0] == pytest.approx(60.0)


def test_rate_limiter_paces_tokens_and_rejects_oversized_requests() -> None:
    now = [0.0]
    limiter = make_limiter(30, 1000, now)
    limiter.wait(600)
    limiter.wait(600)  # 1200 > 1000 in one minute: waits for the first to expire
    assert now[0] >= 60.0
    with pytest.raises(PermanentLLMError, match="request_exceeds_tpm"):
        limiter.wait(1001)


class Echo:
    def __init__(self) -> None:
        self.calls = 0

    def complete(self, req: LLMRequest) -> LLMResponse:
        self.calls += 1
        return LLMResponse(text="ok", input_tokens=7, output_tokens=3)


def req() -> LLMRequest:
    return LLMRequest(
        provider="p",
        model="m",
        system="s",
        messages=(Message(role="user", content="hi"),),
        max_output_tokens=10,
    )


def test_metered_provider_logs_usage_and_stops_at_the_budget(tmp_path: Path) -> None:
    log = UsageLog(tmp_path / "usage.jsonl", Clock(T0))
    inner = Echo()
    guard = BudgetGuard(limits(rpd=4, rpm=100), log)
    metered = MeteredProvider(inner, guard, log, sleep=lambda _: None)
    metered.complete(req())
    metered.complete(req())
    assert log.window("p", "m") == (2, 20)
    with pytest.raises(BudgetExceeded):
        metered.complete(req())
    assert inner.calls == 2  # the third call never reached the provider


def test_failed_attempts_still_count_against_the_budget(tmp_path: Path) -> None:
    class Boom:
        def complete(self, r: LLMRequest) -> LLMResponse:
            raise RuntimeError("provider down")

    log = UsageLog(tmp_path / "usage.jsonl", Clock(T0))
    guard = BudgetGuard(limits(rpd=100, rpm=100), log)
    metered = MeteredProvider(Boom(), guard, log, sleep=lambda _: None)
    with pytest.raises(RuntimeError):
        metered.complete(req())
    assert log.window("p", "m") == (1, 0)


def test_a_new_process_counts_calls_made_just_before_it_started(tmp_path: Path) -> None:
    clock = Clock(T0)
    log = UsageLog(tmp_path / "usage.jsonl", clock)
    log.record("p", "m", 100, 20)  # 12:00:00
    clock.now = T0 + timedelta(seconds=10)
    log.record("p", "m", 50, 10)  # 12:00:10
    log.record("other", "m", 999, 1)  # a different model is ignored
    clock.now = T0 + timedelta(seconds=20)
    assert log.recent("p", "m", 60) == [(20.0, 120), (10.0, 60)]
    clock.now = T0 + timedelta(seconds=65)
    assert log.recent("p", "m", 60) == [(55.0, 60)]  # the 12:00:00 call is now too old


def test_a_seeded_limiter_waits_for_the_previous_runs_calls_to_age_out() -> None:
    now = [1000.0]
    slept: list[float] = []

    def sleep(seconds: float) -> None:
        slept.append(seconds)
        now[0] += seconds

    model = ModelLimits(provider="p", model="m", rpm=2, rpd=100, tpm=10_000)
    limiter = RateLimiter(model, clock=lambda: now[0], sleep=sleep)
    limiter.seed([(10.0, 100), (5.0, 100)])  # two calls in the last 10 seconds: the minute is full
    limiter.wait(100)
    assert slept == [pytest.approx(50.0)]  # until the older call is 60 seconds old


def test_the_metered_provider_seeds_its_limiter_from_the_log(tmp_path: Path) -> None:
    clock = Clock(T0)
    log = UsageLog(tmp_path / "usage.jsonl", clock)
    for _ in range(2):
        log.record("p", "m", 10, 5)
    sleeps: list[float] = []
    mono = [0.0]

    def sleep(seconds: float) -> None:
        sleeps.append(seconds)
        mono[0] += seconds

    class Inner:
        def complete(self, request: LLMRequest) -> LLMResponse:
            return LLMResponse(text="{}", input_tokens=1, output_tokens=1)

    guard = BudgetGuard(limits(rpd=100, rpm=2), log)
    metered = MeteredProvider(Inner(), guard, log, clock=lambda: mono[0], sleep=sleep)
    request = LLMRequest(
        provider="p",
        model="m",
        system="s",
        messages=(Message(role="user", content="hi"),),
        temperature=0.0,
        max_output_tokens=10,
    )
    metered.complete(request)
    assert sleeps and sleeps[0] > 0  # two calls were made a moment ago, so it had to wait

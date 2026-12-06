from __future__ import annotations

import json
from pathlib import Path

import pytest

from invoice_agent.llm import (
    LLMRequest,
    LLMResponse,
    Message,
    RecordingMiss,
    RecordReplayProvider,
    RetryingProvider,
    TransientLLMError,
)


def request(text: str = "hello", **kw: object) -> LLMRequest:
    return LLMRequest.model_validate(
        {
            "provider": "fake",
            "model": "m/1",
            "system": "sys",
            "messages": [Message(role="user", content=text)],
            **kw,
        }
    )


class Counting:
    def __init__(self) -> None:
        self.calls = 0

    def complete(self, req: LLMRequest) -> LLMResponse:
        self.calls += 1
        return LLMResponse(text=f"echo:{req.messages[-1].content}", input_tokens=3, output_tokens=2)


def test_hash_is_stable_and_covers_everything_that_matters() -> None:
    base = request()
    assert base.request_hash() == request().request_hash()
    assert base.request_hash() != request("other").request_hash()
    assert base.request_hash() != request(temperature=0.7).request_hash()
    assert base.request_hash() != request(max_output_tokens=5).request_hash()
    assert base.request_hash() != request(json_output=False).request_hash()
    assert base.request_hash() != base.model_copy(update={"system": "x"}).request_hash()
    assert base.request_hash() != base.model_copy(update={"model": "m/2"}).request_hash()
    assert base.request_hash() != base.model_copy(update={"provider": "other"}).request_hash()


def test_metadata_is_not_part_of_the_hash() -> None:
    assert request(metadata={"case_id": "C-1"}).request_hash() == request().request_hash()


def test_replay_miss_says_re_record_required(tmp_path: Path) -> None:
    replay = RecordReplayProvider("replay", tmp_path)
    with pytest.raises(RecordingMiss, match="re-record required"):
        replay.complete(request())


def test_record_then_replay_round_trip(tmp_path: Path) -> None:
    inner = Counting()
    recorder = RecordReplayProvider("record", tmp_path, inner)
    first = recorder.complete(request("a", metadata={"case_id": "C-1"}))
    assert recorder.complete(request("a")).text == first.text
    assert inner.calls == 1  # the second call reused the recording
    replay = RecordReplayProvider("replay", tmp_path)  # a fresh process
    assert replay.complete(request("a")) == first
    with pytest.raises(RecordingMiss):
        replay.complete(request("b"))
    file = next(tmp_path.glob("*.jsonl"))
    assert file.name == "fake__m_1.jsonl"
    row = json.loads(file.read_text(encoding="utf-8").splitlines()[0])
    assert "metadata" not in row["request"]
    assert row["hash"] == request("a").request_hash()


def test_live_mode_never_reads_or_writes_recordings(tmp_path: Path) -> None:
    inner = Counting()
    live = RecordReplayProvider("live", tmp_path, inner)
    live.complete(request())
    live.complete(request())
    assert inner.calls == 2
    assert list(tmp_path.iterdir()) == []


def test_non_replay_modes_need_a_provider(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="needs a provider"):
        RecordReplayProvider("record", tmp_path)


class Flaky:
    def __init__(self, failures: list[TransientLLMError]) -> None:
        self.failures = failures
        self.calls = 0

    def complete(self, req: LLMRequest) -> LLMResponse:
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        return LLMResponse(text="ok")


def test_retries_with_exponential_backoff_and_retry_after() -> None:
    sleeps: list[float] = []
    errors = [
        TransientLLMError("a"),
        TransientLLMError("b", retry_after=7.0),
        TransientLLMError("c"),
    ]
    flaky = Flaky(errors)
    retrying = RetryingProvider(flaky, max_attempts=4, base_delay=1.0, sleep=sleeps.append)
    assert retrying.complete(request()).text == "ok"
    assert flaky.calls == 4
    assert 1.0 <= sleeps[0] < 1.3  # base delay plus jitter
    assert 7.0 <= sleeps[1] < 7.3  # Retry-After wins
    assert 4.0 <= sleeps[2] < 4.3  # 1 * 2 ** 2


def test_gives_up_after_max_attempts() -> None:
    flaky = Flaky([TransientLLMError("x")] * 5)
    retrying = RetryingProvider(flaky, max_attempts=3, sleep=lambda _: None)
    with pytest.raises(TransientLLMError):
        retrying.complete(request())
    assert flaky.calls == 3

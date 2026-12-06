from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

from invoice_agent.llm import LLMRequest, Message, PermanentLLMError, TransientLLMError
from invoice_agent.providers import (
    GROQ_REASONING_HEADROOM,
    GeminiProvider,
    GroqProvider,
    load_env_file,
    make_provider,
)

SECRET = "-".join(
    ("not", "a", "real", "key")
)  # built at runtime so no scanner mistakes it for a key

Handler = Callable[[httpx.Request], httpx.Response]


def req(model: str, provider: str = "gemini") -> LLMRequest:
    return LLMRequest(
        provider=provider,
        model=model,
        system="SYSTEM TEXT",
        messages=(
            Message(role="user", content="first"),
            Message(role="assistant", content='{"type":"call_tool"}'),
            Message(role="user", content="second"),
        ),
        temperature=0.0,
        max_output_tokens=200,
    )


def client(handler: Handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


GEMINI_OK = {
    "candidates": [{"content": {"parts": [{"text": '{"type":"finish"}'}]}, "finishReason": "STOP"}],
    "usageMetadata": {"promptTokenCount": 11, "candidatesTokenCount": 4},
    "modelVersion": "gemini-x-001",
}


def test_gemini_request_and_response_shape() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = dict(request.headers)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=GEMINI_OK)

    out = GeminiProvider(SECRET, client=client(handler)).complete(req("gemini-3.1-flash-lite"))
    assert out.text == '{"type":"finish"}'
    assert (out.input_tokens, out.output_tokens, out.model_version) == (11, 4, "gemini-x-001")
    assert seen["url"].endswith("/models/gemini-3.1-flash-lite:generateContent")
    assert SECRET not in seen["url"]  # the key travels in a header only
    assert seen["headers"]["x-goog-api-key"] == SECRET
    body = seen["body"]
    assert body["systemInstruction"]["parts"][0]["text"] == "SYSTEM TEXT"
    assert body["generationConfig"] == {
        "temperature": 0.0,
        "maxOutputTokens": 200,
        "responseMimeType": "application/json",
    }
    assert [c["role"] for c in body["contents"]] == ["user", "model", "user"]


def test_gemma_gets_the_system_prompt_inside_the_first_message() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=GEMINI_OK)

    GeminiProvider(SECRET, client=client(handler)).complete(req("gemma-4-31b-it"))
    body = seen["body"]
    assert "systemInstruction" not in body
    assert "responseMimeType" not in body["generationConfig"]
    assert body["contents"][0]["parts"][0]["text"].startswith("SYSTEM TEXT")


def test_groq_request_and_response_shape() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["headers"] = dict(request.headers)
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 9, "completion_tokens": 2},
                "model": "openai/gpt-oss-120b",
            },
        )

    out = GroqProvider(SECRET, client=client(handler)).complete(req("openai/gpt-oss-120b", "groq"))
    assert (out.text, out.input_tokens, out.output_tokens) == ("{}", 9, 2)
    assert seen["headers"]["authorization"] == f"Bearer {SECRET}"
    body = seen["body"]
    assert body["messages"][0] == {"role": "system", "content": "SYSTEM TEXT"}
    assert body["response_format"] == {"type": "json_object"}
    assert body["reasoning_effort"] == "low"
    assert body["max_tokens"] == 200 + GROQ_REASONING_HEADROOM  # room for reasoning tokens


def test_groq_non_reasoning_model_is_sent_unchanged() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}]})

    GroqProvider(SECRET, client=client(handler)).complete(req("some/other-model", "groq"))
    assert "reasoning_effort" not in seen["body"]
    assert seen["body"]["max_tokens"] == 200


def test_groq_json_validation_error_keeps_failed_generation() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={
                "error": {
                    "message": "Failed to validate JSON.",
                    "type": "invalid_request_error",
                    "code": "json_validate_failed",
                    "failed_generation": '{"type":"call_tool","tool":"get_inv',
                }
            },
        )

    with pytest.raises(PermanentLLMError) as info:
        GroqProvider(SECRET, client=client(handler)).complete(req("m", "groq"))
    text = str(info.value)
    assert "json_validate_failed" in text
    assert "get_inv" in text
    assert SECRET not in text


@pytest.mark.parametrize("status", [429, 500, 503])
def test_transient_http_errors_are_retryable_with_retry_after(status: int) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, headers={"retry-after": "3"}, text="slow down")

    with pytest.raises(TransientLLMError) as info:
        GroqProvider(SECRET, client=client(handler)).complete(req("m", "groq"))
    assert info.value.retry_after == 3.0


def test_permanent_errors_do_not_leak_the_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, text="bad request: model not found")

    with pytest.raises(PermanentLLMError) as info:
        GeminiProvider(SECRET, client=client(handler)).complete(req("nope"))
    assert SECRET not in str(info.value)


def test_timeouts_and_network_failures_are_transient() -> None:
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    def refused(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route", request=request)

    for handler in (timeout, refused):
        with pytest.raises(TransientLLMError):
            GeminiProvider(SECRET, client=client(handler)).complete(req("m"))


def test_blocked_or_empty_responses_are_permanent_errors() -> None:
    def blocked(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}})

    with pytest.raises(PermanentLLMError, match="no candidates"):
        GeminiProvider(SECRET, client=client(blocked)).complete(req("m"))


def test_env_file_and_provider_factory(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        '# comment\nGEMINI_API_KEY="abc"\nGROQ_API_KEY=\nLLM_MODE=replay   # note\n',
        encoding="utf-8",
    )
    env = load_env_file(env_file)
    assert env["GEMINI_API_KEY"] == "abc"
    assert env["LLM_MODE"] == "replay"
    assert isinstance(make_provider("gemini", env), GeminiProvider)
    with pytest.raises(PermanentLLMError, match="GROQ_API_KEY"):
        make_provider("groq", env)
    with pytest.raises(PermanentLLMError, match="unknown provider"):
        make_provider("nope", env)
    assert load_env_file(tmp_path / "missing") == {}


def test_groq_retries_once_without_json_mode_when_json_validation_fails() -> None:
    bodies: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        bodies.append(body)
        if "response_format" in body:
            error = {"code": "json_validate_failed", "message": "Failed to validate JSON."}
            return httpx.Response(400, json={"error": error})
        return httpx.Response(
            200, json={"choices": [{"message": {"content": '{"type":"finish"}'}}], "usage": {}}
        )

    out = GroqProvider(SECRET, client=client(handler)).complete(req("openai/gpt-oss-120b", "groq"))
    assert out.text == '{"type":"finish"}'
    assert len(bodies) == 2
    assert "response_format" in bodies[0]
    assert "response_format" not in bodies[1]
    assert bodies[1]["reasoning_effort"] == "low"  # everything else is unchanged


def test_groq_other_permanent_errors_are_not_retried() -> None:
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(400, json={"error": {"code": "model_not_found", "message": "no"}})

    with pytest.raises(PermanentLLMError):
        GroqProvider(SECRET, client=client(handler)).complete(req("m", "groq"))
    assert len(calls) == 1

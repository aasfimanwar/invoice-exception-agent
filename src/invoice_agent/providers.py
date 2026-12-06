"""Gemini and Groq adapters over plain HTTPS (ADR-021). Keys only ever go in a header.

Gemma models are called through the Gemini API without a system instruction or JSON mime type,
because those may not be supported for them (unverified: scripts/probe_models.py checks).
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import httpx

from invoice_agent.llm import (
    LLMRequest,
    LLMResponse,
    PermanentLLMError,
    Provider,
    TransientLLMError,
)

_TRANSIENT_STATUS = {408, 429, 500, 502, 503, 504}

# gpt-oss models reason before they answer, and the reasoning tokens count against the output
# limit. Without headroom the JSON answer can be cut off, which Groq reports as a 400
# "Failed to validate JSON" (ADR-025). The headroom is a provider detail, not part of the
# request hash, so it never invalidates a recording.
GROQ_REASONING_PREFIX = "openai/gpt-oss"
GROQ_REASONING_EFFORT = "low"
GROQ_REASONING_HEADROOM = 1500


def _retry_after(response: httpx.Response) -> float | None:
    raw = response.headers.get("retry-after")
    try:
        return float(raw) if raw is not None else None
    except ValueError:
        return None


def _error_text(response: httpx.Response) -> str:
    """Short error text. Keeps Groq's `code` and `failed_generation` (model output, no secrets)."""
    try:
        error = response.json().get("error")
    except ValueError:
        error = None
    if not isinstance(error, dict):
        return response.text[:300]
    parts = [str(error.get("code") or error.get("type") or "error")]
    parts.append(str(error.get("message", ""))[:120])
    failed = error.get("failed_generation")
    if failed:
        text = failed if isinstance(failed, str) else json.dumps(failed)
        parts.append(f"failed_generation[{len(text)} chars]={text[:300]!r}")
    return " | ".join(parts)


def _post(
    client: httpx.Client, url: str, headers: dict[str, str], body: dict[str, Any]
) -> tuple[dict[str, Any], int]:
    start = time.perf_counter()
    try:
        response = client.post(url, headers=headers, json=body)
    except httpx.TimeoutException as exc:
        raise TransientLLMError("timeout") from exc
    except httpx.TransportError as exc:
        raise TransientLLMError(f"transport error: {type(exc).__name__}") from exc
    latency_ms = int((time.perf_counter() - start) * 1000)
    if response.status_code in _TRANSIENT_STATUS:
        raise TransientLLMError(f"http {response.status_code}", retry_after=_retry_after(response))
    if response.status_code >= 400:
        raise PermanentLLMError(f"http {response.status_code}: {_error_text(response)}")
    try:
        data: dict[str, Any] = response.json()
    except ValueError as exc:
        raise PermanentLLMError("response was not JSON") from exc
    return data, latency_ms


class GeminiProvider:
    def __init__(
        self,
        api_key: str,
        *,
        client: httpx.Client | None = None,
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        timeout: float = 60.0,
    ) -> None:
        self._key = api_key
        self._client = client if client is not None else httpx.Client(timeout=timeout)
        self._base = base_url

    def complete(self, request: LLMRequest) -> LLMResponse:
        gemma = request.model.startswith("gemma")
        contents: list[dict[str, Any]] = []
        for i, m in enumerate(request.messages):
            text = m.content
            if gemma and i == 0 and m.role == "user":
                text = f"{request.system}\n\n{text}"
            role = "user" if m.role == "user" else "model"
            contents.append({"role": role, "parts": [{"text": text}]})
        config: dict[str, Any] = {
            "temperature": request.temperature,
            "maxOutputTokens": request.max_output_tokens,
        }
        body: dict[str, Any] = {"contents": contents, "generationConfig": config}
        if not gemma:
            body["systemInstruction"] = {"parts": [{"text": request.system}]}
            if request.json_output:
                config["responseMimeType"] = "application/json"
        url = f"{self._base}/models/{request.model}:generateContent"
        headers = {"x-goog-api-key": self._key, "content-type": "application/json"}
        data, latency_ms = _post(self._client, url, headers, body)
        candidates = data.get("candidates") or []
        if not candidates:
            raise PermanentLLMError(f"no candidates (feedback: {data.get('promptFeedback')})")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        usage = data.get("usageMetadata") or {}
        return LLMResponse(
            text="".join(str(p.get("text", "")) for p in parts),
            input_tokens=int(usage.get("promptTokenCount", 0)),
            output_tokens=int(usage.get("candidatesTokenCount", 0)),
            model_version=str(data.get("modelVersion", "")),
            latency_ms=latency_ms,
            finish_reason=str(candidates[0].get("finishReason", "")),
        )


class GroqProvider:
    def __init__(
        self,
        api_key: str,
        *,
        client: httpx.Client | None = None,
        base_url: str = "https://api.groq.com/openai/v1",
        timeout: float = 60.0,
    ) -> None:
        self._key = api_key
        self._client = client if client is not None else httpx.Client(timeout=timeout)
        self._base = base_url

    def complete(self, request: LLMRequest) -> LLMResponse:
        messages = [{"role": "system", "content": request.system}]
        messages += [{"role": m.role, "content": m.content} for m in request.messages]
        body: dict[str, Any] = {
            "model": request.model,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_output_tokens,
        }
        if request.model.startswith(GROQ_REASONING_PREFIX):
            body["reasoning_effort"] = GROQ_REASONING_EFFORT
            body["max_tokens"] = request.max_output_tokens + GROQ_REASONING_HEADROOM
        if request.json_output:
            body["response_format"] = {"type": "json_object"}
        headers = {"authorization": f"Bearer {self._key}", "content-type": "application/json"}
        url = f"{self._base}/chat/completions"
        try:
            data, latency_ms = _post(self._client, url, headers, body)
        except PermanentLLMError as exc:
            if "response_format" not in body or "json_validate_failed" not in str(exc):
                raise
            # Groq's JSON mode rejected the reply (ADR-025). The agents parse JSON themselves and
            # repair once, so ask again without JSON mode instead of failing the case.
            plain = {k: v for k, v in body.items() if k != "response_format"}
            data, latency_ms = _post(self._client, url, headers, plain)
        choices = data.get("choices") or []
        if not choices:
            raise PermanentLLMError("no choices in response")
        usage = data.get("usage") or {}
        return LLMResponse(
            text=str((choices[0].get("message") or {}).get("content") or ""),
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
            model_version=str(data.get("model", "")),
            latency_ms=latency_ms,
            finish_reason=str(choices[0].get("finish_reason", "")),
        )


def load_env_file(path: Path) -> dict[str, str]:
    """Read KEY=VALUE lines. Values are returned to the caller and never logged."""
    values: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                values[key.strip()] = value.split(" #")[0].strip().strip('"').strip("'")
    return values


def make_provider(name: str, env: dict[str, str]) -> Provider:
    if name == "gemini":
        key = env.get("GEMINI_API_KEY", "")
        if not key:
            raise PermanentLLMError("GEMINI_API_KEY is not set in .env")
        return GeminiProvider(key)
    if name == "groq":
        key = env.get("GROQ_API_KEY", "")
        if not key:
            raise PermanentLLMError("GROQ_API_KEY is not set in .env")
        return GroqProvider(key)
    raise PermanentLLMError(f"unknown provider {name!r}")

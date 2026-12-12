"""Capability probe: needs real keys in .env and uses a handful of live requests.

For each model it checks (1) it answers with a JSON object, (2) it follows the agent's step
protocol, and (3) it accepts a prompt of about 5,000 tokens (Groq allows 8,000 per minute).
Gemini and Groq model lists are printed so the exact model ids can be confirmed.
Results go to runs/probes/ (no keys are written).
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime

import httpx

from invoice_agent.agent import SYSTEM_PROMPT, case_message, parse_step
from invoice_agent.evalset import load_dataset, load_split, select
from invoice_agent.limits import BudgetGuard, MeteredProvider, UsageLog, load_limits
from invoice_agent.llm import LLMError, LLMRequest, Message, Provider, RetryingProvider
from invoice_agent.policy_file import REPO_ROOT
from invoice_agent.providers import load_env_file, make_provider

KEYWORDS = ("flash", "gemma", "gpt-oss", "qwen")


def list_models(provider: str, key: str) -> list[str]:
    try:
        if provider == "gemini":
            url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"
            data = httpx.get(url, headers={"x-goog-api-key": key}, timeout=30).json()
            return sorted(str(m["name"]).removeprefix("models/") for m in data.get("models", []))
        url = "https://api.groq.com/openai/v1/models"
        data = httpx.get(url, headers={"authorization": f"Bearer {key}"}, timeout=30).json()
        return sorted(str(m["id"]) for m in data.get("data", []))
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        return [f"(could not list models: {type(exc).__name__})"]


def ask(provider: Provider, provider_name: str, model: str, system: str, user: str) -> str:
    request = LLMRequest(
        provider=provider_name,
        model=model,
        system=system,
        messages=(Message(role="user", content=user),),
        max_output_tokens=400,
    )
    return provider.complete(request).text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--targets",
        nargs="+",
        required=True,
        help="provider:model, e.g. gemini:gemini-3.1-flash-lite",
    )
    args = parser.parse_args()
    env = load_env_file(REPO_ROOT / ".env")
    limits = load_limits()
    log = UsageLog(REPO_ROOT / "runs" / "usage.jsonl")
    dataset = load_dataset()
    cases = sorted(select(dataset, load_split(), "dev_subset").cases, key=lambda c: c.case_id)
    sample = case_message(cases[0])
    targets: dict[str, dict[str, str]] = {}
    for provider_name in sorted({t.split(":")[0] for t in args.targets}):
        key = env.get(f"{provider_name.upper()}_API_KEY", "")
        print(f"\n== {provider_name} models available:")
        names = list_models(provider_name, key) if key else ["(no key in .env)"]
        shown = [n for n in names if any(w in n for w in KEYWORDS)]
        print("  " + "\n  ".join(shown or ["(none matched)"]))
    for target in args.targets:
        provider_name, _, model = target.partition(":")
        metered = MeteredProvider(make_provider(provider_name, env), BudgetGuard(limits, log), log)
        provider = RetryingProvider(metered)
        checks: dict[str, str] = {}
        tests = (
            ("json_object", 'Reply with only this JSON object: {"ok": true}', "go"),
            ("step_protocol", SYSTEM_PROMPT, sample),
            ("large_prompt_5k_tokens", SYSTEM_PROMPT, sample + "\n" + ("Context line. " * 1400)),
        )
        for name, system, user in tests:
            text = ""
            try:
                text = ask(provider, provider_name, model, system, user)
                if name == "json_object":
                    json.loads(text.strip().removeprefix("```json").removesuffix("```").strip())
                else:
                    parse_step(text)
                checks[name] = "pass"
            except (LLMError, ValueError) as exc:
                checks[name] = f"FAIL: {type(exc).__name__}: {str(exc)[:500]}"
                if isinstance(exc, ValueError):  # the reply arrived but is not usable: show it
                    checks[name] += f" | reply[{len(text)} chars]: {text[:300]!r}"
        print(f"\n{target}")
        for name, outcome in checks.items():
            print(f"  {name}: {outcome}")
        targets[target] = checks
    out = REPO_ROOT / "runs" / "probes"
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC)
    report = {"when": stamp.isoformat(timespec="seconds"), "targets": targets}
    path = out / f"probe_{stamp.strftime('%Y%m%d_%H%M%S')}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"\nwrote {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

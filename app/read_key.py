"""Read Day 16 settings without executing or printing .env."""
from __future__ import annotations

import os
from pathlib import Path
import re
import shlex
import sys


DEFAULT_MODELS = {
    "openai": "gpt-4.1-mini",
    "gemini": "gemini-3.1-flash-lite",
    "claude": "claude-haiku-5-5",
    "deepseek": "deepseek-flash",
    "deepinfra": "deepseek-ai/DeepSeek-V4.1-Flash-1017",
    "openrouter": "openai/gpt-4.1-mini",
}
SETTINGS = ("LLM_PROVIDER", "LLM_MODEL", "LLM_API_KEY", "OPENROUTER_KEY", "OPENROUTER_MODEL")


def load_settings(env_file: Path | None = None) -> dict[str, str]:
    values = {}
    if env_file is not None and env_file.is_file():
        for line in env_file.read_text().splitlines():
            name, separator, value = line.strip().removeprefix("export ").partition("=")
            name = name.strip()
            if not separator or name not in SETTINGS:
                continue
            try:
                parts = shlex.split(value, comments=True)
            except ValueError:
                raise ValueError(f"Check quoting for {name} in .env.") from None
            if len(parts) > 1:
                raise ValueError(f"Set a single value for {name} in .env.")
            values[name] = parts[0] if parts else ""

    values.update({name: os.environ[name].strip() for name in SETTINGS if name in os.environ})
    return values


def model_settings(values: dict[str, str]) -> tuple[str, str]:
    provider = values.get("LLM_PROVIDER", "").lower()
    if not provider:
        legacy = values.get("OPENROUTER_KEY") or values.get("OPENROUTER_MODEL") or os.getenv("AWS_OPENROUTER_SECRET_ARN")
        provider = "openrouter" if legacy and not values.get("LLM_API_KEY") else "openai"
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Choose LLM_PROVIDER from: {', '.join(DEFAULT_MODELS)}.")

    model = values.get("LLM_MODEL") or (values.get("OPENROUTER_MODEL") if provider == "openrouter" else None)
    model = model or DEFAULT_MODELS[provider]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/@-]*", model):
        raise ValueError("LLM_MODEL must be a model ID without whitespace.")
    return provider, model


def api_key(values: dict[str, str], provider: str) -> str:
    key = values.get("LLM_API_KEY") or (values.get("OPENROUTER_KEY") if provider == "openrouter" else None)
    if not key:
        raise ValueError("Set LLM_API_KEY in .env or in the runtime environment.")
    return key


def read_key(env_file: Path) -> str:
    values = load_settings(env_file)
    return api_key(values, model_settings(values)[0])


if __name__ == "__main__":
    try:
        values = load_settings(Path(sys.argv[1]))
        provider, model = model_settings(values)
        if "--settings" in sys.argv[2:]:
            print(provider, model)
        else:
            sys.stdout.write(api_key(values, provider))
    except (OSError, ValueError) as error:
        sys.exit(str(error))

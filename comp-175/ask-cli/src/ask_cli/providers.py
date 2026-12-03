"""
Pluggable model backends for ask-cli.

One local backend (Ollama, via the CLI) and a couple of remote ones
(Groq and OpenAI, both OpenAI-compatible chat-completions APIs; Anthropic,
its own Messages API) reached over plain HTTPS with no extra dependencies.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/"


class ProviderError(RuntimeError):
    """Raised for any backend failure; the CLI prints it and exits."""


# ---------------------------------------------------------------- ollama --

def _env_with_tarball_ollama() -> dict:
    """Find ollama even on a tarball (no-sudo) install."""
    env = os.environ.copy()
    if shutil.which("ollama") is None:
        home = os.path.expanduser("~")
        tarball_bin = os.path.join(home, "ollama-demo", "bin")
        tarball_ollama = os.path.join(tarball_bin, "ollama")
        if os.path.isfile(tarball_ollama) and os.access(tarball_ollama, os.X_OK):
            env["PATH"] = tarball_bin + os.pathsep + env.get("PATH", "")
            env["OLLAMA_MODELS"] = os.path.join(home, "ollama-demo", "models")
    return env


def _server_up() -> bool:
    try:
        urllib.request.urlopen(OLLAMA_URL, timeout=2)
        return True
    except Exception:
        return False


def _ensure_ollama_running(env: dict) -> None:
    if shutil.which("ollama", path=env.get("PATH")) is None:
        raise ProviderError(
            "ollama is not installed. Install it first:\n"
            "  curl -fsSL https://ollama.com/install.sh | sh"
        )
    if _server_up():
        return
    print("(starting ollama server...)")
    subprocess.Popen(
        ["ollama", "serve"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    for _ in range(15):
        time.sleep(1)
        if _server_up():
            return
    raise ProviderError(
        "cannot reach the ollama server on 127.0.0.1:11434.\n"
        "On WSL this is usually stuck network state. Close this terminal,\n"
        "run  wsl --shutdown  from Windows, reopen Ubuntu, and try again."
    )


def ollama_chat(system: str, user: str, model: str) -> str:
    env = _env_with_tarball_ollama()
    _ensure_ollama_running(env)
    result = subprocess.run(
        ["ollama", "run", model, f"{system}\n\n{user}"],
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if not result.stdout.strip():
        raise ProviderError(
            f"ollama gave no answer (is '{model}' pulled?). Try:\n"
            f"  ollama pull {model}"
        )
    return result.stdout


# ---------------------------------------------------- remote (HTTPS) ----

def _post_json(url: str, headers: dict, payload: dict, timeout: int = 30) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise ProviderError(f"HTTP {e.code} from {url}: {body[:300]}") from e
    except urllib.error.URLError as e:
        raise ProviderError(f"could not reach {url}: {e.reason}") from e


def openai_compatible_chat(
    system: str, user: str, model: str, base_url: str, api_key: str
) -> str:
    data = _post_json(
        base_url.rstrip("/") + "/chat/completions",
        {"Authorization": f"Bearer {api_key}"},
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        },
    )
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise ProviderError(f"unexpected response shape: {data}") from e


def anthropic_chat(system: str, user: str, model: str, api_key: str) -> str:
    data = _post_json(
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": api_key, "anthropic-version": "2023-06-01"},
        {
            "model": model,
            "max_tokens": 300,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        },
    )
    try:
        return data["content"][0]["text"]
    except (KeyError, IndexError) as e:
        raise ProviderError(f"unexpected response shape: {data}") from e


# --------------------------------------------------------------- registry --

PROVIDERS = {
    "ollama": {
        "label": "Ollama (local)",
        "default_model": "llama3.2:3b",
        "needs_key": None,
    },
    "groq": {
        "label": "Groq (remote)",
        "default_model": "llama-3.1-8b-instant",
        "needs_key": "GROQ_API_KEY",
        "base_url": "https://api.groq.com/openai/v1",
    },
    "openai": {
        "label": "OpenAI (remote)",
        "default_model": "gpt-4o-mini",
        "needs_key": "OPENAI_API_KEY",
        "base_url": "https://api.openai.com/v1",
    },
    "anthropic": {
        "label": "Anthropic (remote)",
        "default_model": "claude-haiku-5-5",
        "needs_key": "ANTHROPIC_API_KEY",
    },
}


def chat(provider: str, model: str, system: str, user: str) -> str:
    cfg = PROVIDERS[provider]
    if provider == "ollama":
        return ollama_chat(system, user, model)

    key_env = cfg["needs_key"]
    api_key = os.environ.get(key_env)
    if not api_key:
        raise ProviderError(
            f"{cfg['label']} needs an API key. Set it first:\n"
            f"  export {key_env}=..."
        )
    if provider == "anthropic":
        return anthropic_chat(system, user, model, api_key)
    return openai_compatible_chat(system, user, model, cfg["base_url"], api_key)

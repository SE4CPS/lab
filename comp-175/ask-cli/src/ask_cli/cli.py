"""
ask - plain English in, Linux command out, confirm, run, interpret.

COMP-175 System Admin & Security, Module 15 (AI in the Terminal).

Usage:   ask how much disk space is free
         ask --provider groq how much disk space is free
         ask --list-providers

Defaults to a local model (Ollama); pass --provider to use a remote one
instead (Groq, OpenAI, Anthropic), each needing its own API key env var.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

from .providers import PROVIDERS, ProviderError, chat

DANGEROUS_RE = re.compile(r"\brm\b|\bdd\b|mkfs|\bshutdown\b|\breboot\b")

CONTEXT = """You translate a plain-English request into exactly one safe,
common Linux command. Reply with ONLY two lines: the command, then a
"# comment" explaining it. No markdown, no backticks, no other text.
Only use real Linux commands. Examples:

Request: where am I
pwd
# prints the folder you are currently in

Request: show hidden files too
ls -a
# lists all files, including hidden ones

Request: who am I logged in as
whoami
# prints your username

Request: make a folder called notes
mkdir notes
# creates a new folder named notes"""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ask",
        description="Plain English in, Linux command out: confirm, run, interpret.",
    )
    parser.add_argument(
        "-p", "--provider",
        choices=sorted(PROVIDERS),
        default=os.environ.get("ASK_PROVIDER", "ollama"),
        help="which model backend to use (default: %(default)s, or $ASK_PROVIDER)",
    )
    parser.add_argument(
        "-m", "--model",
        default=os.environ.get("ASK_MODEL"),
        help="override the provider's default model (or set $ASK_MODEL)",
    )
    parser.add_argument(
        "--list-providers",
        action="store_true",
        help="list supported providers and their default models, then exit",
    )
    parser.add_argument(
        "request",
        nargs="*",
        help="your request, in plain English",
    )
    return parser


def _print_providers() -> None:
    print("supported providers:")
    for name, cfg in PROVIDERS.items():
        key = f"  (needs ${cfg['needs_key']})" if cfg["needs_key"] else "  (local, no key)"
        print(f"  {name:10s} {cfg['label']:16s} default model: {cfg['default_model']}{key}")


def _clean_answer(raw: str) -> str:
    lines = [ln for ln in raw.replace("```", "").splitlines() if ln.strip() != ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)

    if args.list_providers:
        _print_providers()
        return 0

    request = " ".join(args.request).strip()
    if not request:
        parser.print_usage()
        print("example: ask how much disk space is free")
        print("         ask --provider groq how much disk space is free")
        print("         ask --list-providers")
        return 1

    provider = args.provider
    model = args.model or PROVIDERS[provider]["default_model"]
    print(f"(using {PROVIDERS[provider]['label']}, model: {model})")

    try:
        answer = _clean_answer(chat(provider, model, CONTEXT, f"Request: {request}"))
    except ProviderError as e:
        print(f"error: {e}")
        return 1

    if not answer:
        print("error: the model gave no answer.")
        return 1

    print()
    print(answer)
    print()

    cmd = answer.splitlines()[0]
    if DANGEROUS_RE.search(cmd):
        print("!! careful: this command deletes data or stops the machine")

    try:
        ok = input("Run it? [y/N] ").strip()
    except (EOFError, KeyboardInterrupt):
        ok = "n"
    if ok.lower() != "y":
        return 0

    print()
    print(f"$ {cmd}")
    result = subprocess.run(
        cmd, shell=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    output = "\n".join((result.stdout + result.stderr).splitlines()[:20])
    print(output)
    print()

    try:
        interpretation = chat(
            provider,
            model,
            "You interpret the output of a Linux command for a beginner, "
            "in two short sentences.",
            f"The command was '{cmd}'. Its output:\n\n{output}",
        )
    except ProviderError as e:
        print(f"error interpreting output: {e}")
        return 0
    print(interpretation.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())

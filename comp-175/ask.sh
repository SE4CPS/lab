#!/bin/bash
# ask.sh - plain English in, Linux command out, confirm, run, interpret.
# COMP-175 System Admin & Security, Module 15 (AI in the Terminal).
# Usage:  ./ask.sh how much disk space is free
# Needs:  ollama (https://ollama.com) with the llama3.2:3b model pulled.

MODEL="llama3.2:3b"
REQUEST="$*"

if [ -z "$REQUEST" ]; then
  echo "usage: ./ask.sh <your request, in plain English>"
  echo "example: ./ask.sh how much disk space is free"
  exit 1
fi

# Find ollama even on a tarball (no-sudo) install.
if ! command -v ollama > /dev/null && [ -x "$HOME/ollama-demo/bin/ollama" ]; then
  export PATH="$HOME/ollama-demo/bin:$PATH"
  export OLLAMA_MODELS="$HOME/ollama-demo/models"
fi
if ! command -v ollama > /dev/null; then
  echo "error: ollama is not installed. Install it first:"
  echo "  curl -fsSL https://ollama.com/install.sh | sh"
  exit 1
fi

# Start the server if it is not already answering, then WAIT until it
# responds: a fixed sleep is not enough on a slow first start.
up() { curl -s --max-time 2 http://127.0.0.1:11434/ > /dev/null; }
if ! up; then
  echo "(starting ollama server...)"
  nohup ollama serve > /dev/null 2>&1 &
  for _ in $(seq 1 15); do
    sleep 1
    up && break
  done
fi
if ! up; then
  echo "error: cannot reach the ollama server on 127.0.0.1:11434."
  echo "On WSL this is usually stuck network state. Close this terminal,"
  echo "run  wsl --shutdown  from Windows, reopen Ubuntu, and try again."
  exit 1
fi

CONTEXT='You translate a plain-English request into exactly one safe,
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
# creates a new folder named notes'

ANSWER=$(ollama run "$MODEL" "$CONTEXT

Request: $REQUEST" < /dev/null | sed 's/```//g' | sed '/^$/d')

if [ -z "$ANSWER" ]; then
  echo "error: the model gave no answer. Is it pulled? Try:"
  echo "  ollama pull $MODEL"
  exit 1
fi

echo ""
echo "$ANSWER"
echo ""

CMD=$(echo "$ANSWER" | head -1)
if echo "$CMD" | grep -qE '\brm\b|\bdd\b|mkfs|\bshutdown\b|\breboot\b'; then
  echo "!! careful: this command deletes data or stops the machine"
fi

read -p "Run it? [y/N] " OK
[ "$OK" = "y" ] || exit 0

echo ""
echo "\$ $CMD"
OUTPUT=$(bash -c "$CMD" 2>&1 | head -20)
echo "$OUTPUT"
echo ""

ollama run "$MODEL" "In two short sentences, interpret this output of
the command '$CMD' for a beginner:

$OUTPUT" < /dev/null

#!/usr/bin/env bash
# OpenAI Codex Deterministic Verification Gate (portable across any repository)
set -euo pipefail
echo "=== Codex Deterministic Verification Gate ==="

ran_any=0
if [ -f Makefile ]; then
  for target in test eval-check replay-check ablation pass-k eval-trail; do
    if grep -qE "^${target}:" Makefile 2>/dev/null; then
      echo "-> make ${target}"
      make "${target}"
      ran_any=1
    fi
  done
fi

if [ "$ran_any" -eq 0 ]; then
  if command -v uv >/dev/null 2>&1 && [ -f pyproject.toml ] && [ -d tests ]; then
    echo "-> uv run pytest"
    uv run pytest
  elif command -v pytest >/dev/null 2>&1 && [ -d tests ]; then
    echo "-> pytest"
    pytest
  fi
fi

if command -v harness-kit >/dev/null 2>&1 && [ -f config/harness.yaml ]; then
  if harness-kit doctor --help 2>&1 | grep -q -- "--tool"; then
    echo "-> harness-kit doctor --repo . --tool codex"
    harness-kit doctor --repo . --tool codex
  else
    echo "-> harness-kit doctor --repo ."
    harness-kit doctor --repo .
  fi
fi

echo "=== ALL GATES PASSED ==="

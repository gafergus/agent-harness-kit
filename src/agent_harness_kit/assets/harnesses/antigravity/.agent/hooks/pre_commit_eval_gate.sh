#!/usr/bin/env bash
# Pre-commit / Stop Hook: Enforce tests + pre-registered eval gate before finishing.
set -euo pipefail

if [ -f Makefile ] && grep -qE "^test:" Makefile 2>/dev/null; then
  make test
elif command -v uv >/dev/null 2>&1 && [ -f pyproject.toml ]; then
  uv run pytest
elif command -v pytest >/dev/null 2>&1 && [ -d tests ]; then
  pytest
fi

if [ -f Makefile ] && grep -qE "^eval-check:" Makefile 2>/dev/null; then
  make eval-check
fi

#!/usr/bin/env bash
# Pre-commit / Stop Hook: Enforce tests + pre-registered eval gate before any commit.
set -euo pipefail
make test
if grep -q "eval-check:" Makefile 2>/dev/null; then
  make eval-check
fi

#!/usr/bin/env bash
# COMPILED FROM config/harness.yaml (hash=ff730228e55f88ea)
set -euo pipefail
echo '=== Codex Deterministic Verification Gate ==='
make test
make eval-check
make replay-check
make ablation
make pass-k
make eval-trail
echo '=== ALL GATES PASSED ==='

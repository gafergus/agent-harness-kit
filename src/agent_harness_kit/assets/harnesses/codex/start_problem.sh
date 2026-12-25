#!/usr/bin/env bash
# OpenAI Codex Entrypoint: Launch the Business-Problem-to-Harness Wizard
set -euo pipefail
python3 -m b2a.wizard "$@"

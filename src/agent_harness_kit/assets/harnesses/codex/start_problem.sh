#!/usr/bin/env bash
# OpenAI Codex Entrypoint: Launch b2a wizard if installed, or scaffold a v3.0 task workspace directly.
set -euo pipefail

if python3 -c "import b2a.wizard" >/dev/null 2>&1; then
  exec python3 -m b2a.wizard "$@"
fi

RUN_DIR="${1:-runs/current}"
mkdir -p "$RUN_DIR"
for tmpl in CONTRACT.yaml TASK_STATE.yaml HANDOFF_PACKAGE.yaml REJECTION_RETURN.yaml; do
  if [ -f "harnesses/templates/${tmpl}" ] && [ ! -f "${RUN_DIR}/${tmpl}" ]; then
    cp "harnesses/templates/${tmpl}" "${RUN_DIR}/${tmpl}"
  fi
done
echo "Initialized v3.0 Codex task workspace in ${RUN_DIR}/ (CONTRACT.yaml + TASK_STATE.yaml)."

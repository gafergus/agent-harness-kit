"""SessionStart / PreCompact Hook: Re-inject targets.json & HANDOFF.md invariants."""

from __future__ import annotations

import json
from pathlib import Path


def build_context_banner(repo_root: Path = Path(".")) -> str:
    lines = ["=== Session Context & Non-Negotiable Invariants ==="]
    targets = repo_root / "config/targets.json"
    if targets.exists():
        data = json.loads(targets.read_text(encoding="utf-8"))
        lines.append(f"Pre-Registered Targets ({data.get('pre_registered_date', 'n/a')}): {json.dumps(data.get('targets', {}))}")
    handoff = repo_root / "HANDOFF.md"
    if handoff.exists():
        lines.append("Active HANDOFF.md detected — review open blockers before editing.")
    lines.append("Reminder: Never read sealed hold-outs. Run `make test && make eval-check` before finishing.")
    return "\n".join(lines)


if __name__ == "__main__":
    print(build_context_banner())

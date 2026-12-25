"""PreToolUse Hook: Block sealed hold-out reads and destructive shell commands."""

from __future__ import annotations

import json
import re
import sys

BLOCKED_PATTERNS = [
    re.compile(r"holdout_sealed", re.IGNORECASE),
    re.compile(r"\brm\s+-rf\s+(/|\.|~|\*)", re.IGNORECASE),
    re.compile(r"\bgit\s+push\s+.*--force\b", re.IGNORECASE),
    re.compile(r"\bDROP\s+(TABLE|DATABASE)\b", re.IGNORECASE),
]


def check_command(cmd: str) -> str | None:
    for pat in BLOCKED_PATTERNS:
        if pat.search(cmd):
            return f"Blocked by PreToolUse guardrail ({pat.pattern})"
    return None


if __name__ == "__main__":
    raw = sys.stdin.read().strip()
    if not raw:
        sys.exit(0)
    try:
        payload = json.loads(raw)
        cmd = str(payload.get("tool_input", {}).get("command", ""))
    except Exception:
        cmd = raw
    reason = check_command(cmd)
    if reason:
        print(f"[GUARD-BLOCKED] {reason}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)

"""PostToolUse Hook: Scan written/edited files or CLI args for unredacted PII / bank account leaks."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PATTERNS = [
    re.compile(r"\b\d{2}-\d{7}\b"),
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\bACCT-\d{8,12}\b"),
    re.compile(r"\bIBAN-[A-Z0-9]{12,24}\b"),
]


def scan_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits: list[str] = []
    for pat in PATTERNS:
        hits.extend(pat.findall(text))
    return hits


def _paths_from_stdin() -> list[Path]:
    if sys.stdin.isatty():
        return []
    raw = sys.stdin.read().strip()
    if not raw:
        return []
    try:
        payload = json.loads(raw)
    except Exception:
        return []
    tool_input = payload.get("tool_input", {}) if isinstance(payload, dict) else {}
    candidates = []
    for key in ("file_path", "path", "TargetFile", "Path"):
        val = tool_input.get(key)
        if isinstance(val, str) and val:
            candidates.append(Path(val))
    return candidates


if __name__ == "__main__":
    targets = [Path(arg) for arg in sys.argv[1:]] or _paths_from_stdin()
    failed = False
    for p in targets:
        if p.is_file():
            found = scan_file(p)
            if found:
                print(f"[PII-HOOK-FAIL] {p}: found {len(found)} unredacted pattern(s)", file=sys.stderr)
                failed = True
    sys.exit(2 if (failed and not sys.argv[1:]) else (1 if failed else 0))

"""Hook: Scan staged diffs or audit logs for unredacted PII / bank account leaks."""

from __future__ import annotations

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


if __name__ == "__main__":
    failed = False
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.is_file():
            found = scan_file(p)
            if found:
                print(f"[PII-HOOK-FAIL] {p}: found {len(found)} unredacted pattern(s)")
                failed = True
    sys.exit(1 if failed else 0)

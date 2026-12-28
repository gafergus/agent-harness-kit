"""Eval Gate Hook: Enforce pre-registered targets and artifact-bound verification before SUCCESS."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def _git_head(repo_root: Path) -> str | None:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return None


def check_eval_gate(repo_root: Path = Path(".")) -> tuple[bool, list[str]]:
    """Verify pre-registered targets and commit-bound eval status when experimental evals are active."""
    errors: list[str] = []
    sci_cfg = repo_root / ".sci-agent/project.json"
    if sci_cfg.is_file():
        data = json.loads(sci_cfg.read_text(encoding="utf-8"))
        if data.get("eval_mode") == "experimental_12_step":
            targets_path = repo_root / ".sci-evals/targets.json"
            if not targets_path.is_file():
                errors.append("Experimental eval mode is active, but .sci-evals/targets.json is missing.")
            verdict_path = repo_root / ".sci-evals/latest_verdict.json"
            if verdict_path.is_file():
                verdict = json.loads(verdict_path.read_text(encoding="utf-8"))
                head = _git_head(repo_root)
                bound = verdict.get("verified_commit_sha")
                if head and bound and head != bound:
                    errors.append(f"Eval verdict is stale: verified_commit_sha ({bound[:8]}) != HEAD ({head[:8]}).")
    return (len(errors) == 0, errors)


if __name__ == "__main__":
    ok, errs = check_eval_gate(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("."))
    if not ok:
        for e in errs:
            print(f"[EVAL-GATE-BLOCK] {e}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)

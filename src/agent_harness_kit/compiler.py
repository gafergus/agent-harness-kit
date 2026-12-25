"""Single-Source-of-Truth Compiler & Harness Doctor for Any Target Repository."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def compile_repo_harness(repo_root: Path = Path(".")) -> dict[str, Any]:
    """Compile config/harness.yaml inside a target repo into synced GEMINI.md, CLAUDE.md, and AGENTS.md."""
    spec_path = repo_root / "config/harness.yaml"
    raw = spec_path.read_text(encoding="utf-8")
    spec = yaml.safe_load(raw)
    spec_hash = _sha256_text(raw)

    never_lines = "\n".join(f"- {item}" for item in spec.get("never_do", []))
    ask_lines = "\n".join(f"- {item}" for item in spec.get("ask_before_acting", []))
    term_lines = "\n".join(f"- {item}" for item in spec.get("terminal_states", []))
    verify_cmds = " && ".join(spec.get("mandatory_verification_commands", ["pytest"]))
    b = spec.get("budgets", {})
    tfe = spec.get("tool_failure_envelope", {})
    rec = spec.get("reconciliation_protocol", {})
    ap = spec.get("approval_packet_schema", {})
    sub_rows = "\n".join(
        f"| `{s['name']}` | `{s['access']}` | {s['role']} |" for s in spec.get("subagents", [])
    )

    def _render(title: str) -> str:
        return (
            f"<!-- COMPILED FROM config/harness.yaml (hash={spec_hash}) -->\n"
            f"# {title}\n\n"
            f"> **Philosophy:** {spec.get('project_philosophy', '')}\n\n"
            f"## Task Contract & Distinct Terminal States (v3.0)\n"
            f"- Separate immutable requirements from mutable `working_hypotheses` in `harnesses/templates/CONTRACT.yaml`.\n"
            f"- Maintain `TASK_STATE.yaml` (`confirmed`, `rejected` hypotheses + evidence, `next`, `unverified`).\n"
            f"{term_lines}\n\n"
            f"## Budgets & Tool Failure Taxonomy\n"
            f"- Max tool calls: `{b.get('max_tool_calls_per_task', 40)}` | Anti-doom-loop RCA after `{b.get('max_consecutive_test_failures_before_rca', 3)}` failures.\n"
            f"- Tool statuses: `{', '.join(tfe.get('statuses', []))}` — {tfe.get('rule', '')}\n\n"
            f"## Never Do\n{never_lines}\n\n"
            f"## Ask Before Acting & Approval Packets\n{ask_lines}\n"
            f"- Required fields: `{', '.join(ap.get('required_fields', []))}`\n\n"
            f"## Reconciliation Recovery\n"
            f"- External action states: `{' -> '.join(rec.get('external_action_states', []))}`\n"
            f"- {rec.get('rule', '')}\n\n"
            f"## Subagent Isolation\n| Subagent | Access | Role |\n| :--- | :--- | :--- |\n{sub_rows}\n\n"
            f"## Verification Gate\n```bash\n{verify_cmds}\n```\n"
        )

    written: dict[str, str] = {}
    for rel, title in [
        ("GEMINI.md", "GEMINI.md — Production Agent Harness (Antigravity & Gemini CLI)"),
        ("CLAUDE.md", "CLAUDE.md — Production Agent Harness (Claude Code)"),
        ("AGENTS.md", "AGENTS.md — Production Agent Harness (OpenAI Codex)"),
    ]:
        out = _render(title)
        p = repo_root / rel
        p.write_text(out, encoding="utf-8")
        written[rel] = _sha256_text(out)

    manifest = {"source_hash": spec_hash, "compiled_files": written}
    mp = repo_root / "harnesses/compiled_manifest.json"
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def run_doctor(repo_root: Path = Path(".")) -> dict[str, Any]:
    """Audit any repository for v3.0 harness completeness and SHA-256 semantic parity."""
    checks = {
        "config_harness_yaml": (repo_root / "config/harness.yaml").exists(),
        "gemini_md": (repo_root / "GEMINI.md").exists(),
        "claude_md": (repo_root / "CLAUDE.md").exists(),
        "agents_md": (repo_root / "AGENTS.md").exists(),
        "claude_settings_json": (repo_root / ".claude/settings.json").exists(),
        "antigravity_mcp_config": (repo_root / "mcp_config.json").exists(),
        "codex_verify_sh": (repo_root / "codex_verify.sh").exists(),
        "template_contract_yaml": (repo_root / "harnesses/templates/CONTRACT.yaml").exists(),
        "template_task_state_yaml": (repo_root / "harnesses/templates/TASK_STATE.yaml").exists(),
        "template_handoff_package_yaml": (repo_root / "harnesses/templates/HANDOFF_PACKAGE.yaml").exists(),
        "template_rejection_return_yaml": (repo_root / "harnesses/templates/REJECTION_RETURN.yaml").exists(),
    }
    parity_ok = False
    mp = repo_root / "harnesses/compiled_manifest.json"
    sp = repo_root / "config/harness.yaml"
    if mp.exists() and sp.exists():
        manifest = json.loads(mp.read_text(encoding="utf-8"))
        parity_ok = manifest.get("source_hash") == _sha256_text(sp.read_text(encoding="utf-8"))
    checks["semantic_parity"] = parity_ok
    passed = sum(1 for v in checks.values() if v)
    return {"all_passed": passed == len(checks), "passed": passed, "total": len(checks), "checks": checks}

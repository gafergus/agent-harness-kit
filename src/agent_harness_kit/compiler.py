"""Single-Source-of-Truth Compiler & Harness Doctor for Any Target Repository."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Literal

import yaml

ToolChoice = Literal["antigravity", "claude-code", "codex", "all"]


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def write_parity_manifest(repo_root: Path = Path(".")) -> dict[str, Any]:
    """Record SHA-256 parity manifest for config/harness.yaml and installed tool instruction files."""
    spec_path = repo_root / "config/harness.yaml"
    spec_hash = _sha256_text(spec_path.read_text(encoding="utf-8"))
    compiled_files: dict[str, str] = {}
    for rel in ("GEMINI.md", "CLAUDE.md", "AGENTS.md"):
        p = repo_root / rel
        if p.exists():
            compiled_files[rel] = _sha256_text(p.read_text(encoding="utf-8"))
    manifest = {"source_hash": spec_hash, "compiled_files": compiled_files}
    mp = repo_root / "harnesses/compiled_manifest.json"
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def compile_repo_harness(repo_root: Path = Path("."), tool: ToolChoice = "all") -> dict[str, Any]:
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
            f"- Tool statuses: `{', '.join(tfe.get('statuses', []))}`: {tfe.get('rule', '')}\n\n"
            f"## Never Do\n{never_lines}\n\n"
            f"## Ask Before Acting & Approval Packets\n{ask_lines}\n"
            f"- Required fields: `{', '.join(ap.get('required_fields', []))}`\n\n"
            f"## Reconciliation Recovery\n"
            f"- External action states: `{' -> '.join(rec.get('external_action_states', []))}`\n"
            f"- {rec.get('rule', '')}\n\n"
            f"## Subagent Isolation\n| Subagent | Access | Role |\n| :--- | :--- | :--- |\n{sub_rows}\n\n"
            f"## Verification Gate\n```bash\n{verify_cmds}\n```\n"
        )

    targets = [
        ("antigravity", "GEMINI.md", "GEMINI.md: Production Agent Harness (Antigravity & Gemini CLI)"),
        ("claude-code", "CLAUDE.md", "CLAUDE.md: Production Agent Harness (Claude Code)"),
        ("codex", "AGENTS.md", "AGENTS.md: Production Agent Harness (OpenAI Codex)"),
    ]
    selected = [t for t in targets if tool == "all" or t[0] == tool]

    written: dict[str, str] = {}
    for _, rel, title in selected:
        out = _render(title)
        p = repo_root / rel
        p.write_text(out, encoding="utf-8")
        written[rel] = _sha256_text(out)

    manifest = {"source_hash": spec_hash, "compiled_files": written}
    mp = repo_root / "harnesses/compiled_manifest.json"
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def _claude_hook_paths_exist(repo_root: Path) -> bool:
    sp = repo_root / ".claude/settings.json"
    if not sp.exists():
        return False
    try:
        cfg = json.loads(sp.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    hooks_cfg = cfg.get("hooks", {})
    if not isinstance(hooks_cfg, dict) or not hooks_cfg:
        return False
    for entries in hooks_cfg.values():
        for entry in entries:
            for h in entry.get("hooks", []):
                cmd = str(h.get("command", ""))
                m = re.search(r"(?:python3|bash)\s+([^\s]+)", cmd)
                if m:
                    rel_script = m.group(1)
                    if not (repo_root / rel_script).is_file():
                        return False
    return True


def _is_valid_json(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return True
    except json.JSONDecodeError:
        return False


def run_doctor(repo_root: Path = Path("."), tool: ToolChoice = "all") -> dict[str, Any]:
    """Audit any repository for v3.0 harness completeness, valid hook paths, and SHA-256 semantic parity."""
    tools = ["antigravity", "claude-code", "codex"] if tool == "all" else [tool]
    checks: dict[str, bool] = {
        "config_harness_yaml": (repo_root / "config/harness.yaml").is_file(),
        "template_contract_yaml": (repo_root / "harnesses/templates/CONTRACT.yaml").is_file(),
        "template_task_state_yaml": (repo_root / "harnesses/templates/TASK_STATE.yaml").is_file(),
        "template_handoff_package_yaml": (repo_root / "harnesses/templates/HANDOFF_PACKAGE.yaml").is_file(),
        "template_rejection_return_yaml": (repo_root / "harnesses/templates/REJECTION_RETURN.yaml").is_file(),
    }

    if "antigravity" in tools:
        checks["gemini_md"] = (repo_root / "GEMINI.md").is_file()
        checks["antigravity_rules"] = (repo_root / ".agent/rules").is_dir()
        checks["antigravity_skills"] = (repo_root / ".agent/skills").is_dir()
        checks["antigravity_hooks"] = (repo_root / ".agent/hooks/destructive_and_holdout_guard.py").is_file()
        checks["antigravity_mcp_config"] = _is_valid_json(repo_root / "mcp_config.json")

    if "claude-code" in tools:
        checks["claude_md"] = (repo_root / "CLAUDE.md").is_file()
        checks["claude_settings_json"] = _is_valid_json(repo_root / ".claude/settings.json")
        checks["claude_agents_dir"] = (repo_root / ".claude/agents").is_dir()
        checks["claude_commands_dir"] = (repo_root / ".claude/commands").is_dir()
        checks["claude_hook_scripts_resolved"] = _claude_hook_paths_exist(repo_root)

    if "codex" in tools:
        checks["agents_md"] = (repo_root / "AGENTS.md").is_file()
        cv = repo_root / "codex_verify.sh"
        sp_sh = repo_root / "start_problem.sh"
        checks["codex_verify_sh_executable"] = cv.is_file() and os.access(cv, os.X_OK)
        checks["codex_start_problem_sh_executable"] = sp_sh.is_file() and os.access(sp_sh, os.X_OK)

    parity_ok = False
    mp = repo_root / "harnesses/compiled_manifest.json"
    sp = repo_root / "config/harness.yaml"
    if mp.is_file() and sp.is_file():
        manifest = json.loads(mp.read_text(encoding="utf-8"))
        parity_ok = manifest.get("source_hash") == _sha256_text(sp.read_text(encoding="utf-8"))
    checks["semantic_parity"] = parity_ok

    passed = sum(1 for v in checks.values() if v)
    return {"tool": tool, "all_passed": passed == len(checks), "passed": passed, "total": len(checks), "checks": checks}

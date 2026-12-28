"""Safe, Non-Destructive Harness Installer, Merger & Adopter for Existing Repositories."""

from __future__ import annotations

import datetime as dt
import json
import re
import shutil
from pathlib import Path
from typing import Any, Literal

ToolChoice = Literal["antigravity", "claude-code", "codex", "all"]
InstallMode = Literal["skip", "merge", "adopt", "overwrite"]
TierChoice = Literal["global", "repo", "subdir", "layered"]

_ASSETS_ROOT = Path(__file__).resolve().parent / "assets"
_BEGIN_MARKER = "<!-- BEGIN:HARNESS-ENGINEERING-V3 -->"
_END_MARKER = "<!-- END:HARNESS-ENGINEERING-V3 -->"
_MARKER_RE = re.compile(re.escape(_BEGIN_MARKER) + r".*?" + re.escape(_END_MARKER), re.DOTALL)


def detect_existing_harness(dest: Path) -> dict[str, Any]:
    """Detect any existing agent harness files in a target repository without modifying them."""
    candidates = [
        "GEMINI.md",
        "CLAUDE.md",
        "AGENTS.md",
        ".agent/rules",
        ".agent/skills",
        ".agent/hooks",
        ".claude/settings.json",
        ".claude/agents",
        ".claude/commands",
        "mcp_config.json",
        "config/harness.yaml",
        "codex_verify.sh",
        "harnesses/templates/CONTRACT.yaml",
        "harnesses/templates/TASK_STATE.yaml",
    ]
    found = [rel for rel in candidates if (dest / rel).exists()]
    missing_v3 = [
        rel
        for rel in [
            "harnesses/templates/CONTRACT.yaml",
            "harnesses/templates/TASK_STATE.yaml",
            "harnesses/templates/HANDOFF_PACKAGE.yaml",
            "harnesses/templates/REJECTION_RETURN.yaml",
        ]
        if not (dest / rel).exists()
    ]
    return {
        "has_existing_harness": bool(found),
        "detected_paths": found,
        "count": len(found),
        "optional_v3_templates_missing": missing_v3,
    }


def _backup_file(dst: Path, backup_root: Path, base_dir: Path, dry_run: bool, backed_up: list[str]) -> None:
    if not dst.exists():
        return
    try:
        rel = dst.relative_to(base_dir)
    except ValueError:
        rel = Path(dst.name)
    bpath = backup_root / rel
    backed_up.append(str(bpath))
    if not dry_run:
        bpath.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, bpath)


def _merge_markdown(existing: str, incoming: str) -> str:
    managed_block = f"{_BEGIN_MARKER}\n{incoming.strip()}\n{_END_MARKER}"
    if _MARKER_RE.search(existing):
        return _MARKER_RE.sub(lambda _: managed_block, existing)
    sep = "\n\n" if existing.strip() else ""
    return f"{existing.rstrip()}{sep}{managed_block}\n"


def _deep_merge_json(existing: Any, incoming: Any) -> Any:
    if isinstance(existing, dict) and isinstance(incoming, dict):
        merged = dict(existing)
        for k, v in incoming.items():
            merged[k] = _deep_merge_json(merged[k], v) if k in merged else v
        return merged
    if isinstance(existing, list) and isinstance(incoming, list):
        merged_list = list(existing)
        for item in incoming:
            if item not in merged_list:
                merged_list.append(item)
        return merged_list
    return existing


def _ensure_executable_if_script(dst: Path) -> None:
    if dst.suffix.lower() == ".sh" and dst.exists():
        dst.chmod(dst.stat().st_mode | 0o111)


def _install_file(
    src: Path,
    dst: Path,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not dst.exists():
        report["installed"].append(str(dst))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            _ensure_executable_if_script(dst)
        return

    if mode == "skip":
        report["skipped"].append(str(dst))
        return

    if mode == "overwrite":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["overwritten"].append(str(dst))
        if not dry_run:
            shutil.copy2(src, dst)
            _ensure_executable_if_script(dst)
        return

    if mode == "merge":
        suffix = dst.suffix.lower()
        if suffix == ".md":
            _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
            report["merged"].append(str(dst))
            if not dry_run:
                dst.write_text(
                    _merge_markdown(dst.read_text(encoding="utf-8"), src.read_text(encoding="utf-8")),
                    encoding="utf-8",
                )
            return
        if suffix == ".json":
            try:
                old_obj = json.loads(dst.read_text(encoding="utf-8"))
                new_obj = json.loads(src.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                report["skipped"].append(str(dst))
                return
            _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
            report["merged"].append(str(dst))
            if not dry_run:
                dst.write_text(json.dumps(_deep_merge_json(old_obj, new_obj), indent=2) + "\n", encoding="utf-8")
            return
        report["skipped"].append(str(dst))


def _copy_item(
    src: Path,
    dst: Path,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not src.exists():
        return
    if src.is_dir():
        for child in sorted(src.rglob("*")):
            if child.is_file() and "__pycache__" not in child.parts:
                _install_file(child, dst / child.relative_to(src), mode, dry_run, backup_root, base_dir, report)
    else:
        _install_file(src, dst, mode, dry_run, backup_root, base_dir, report)


def _render_subdir_rule_md(tool_file: str, subdir_rel: str, rule_text: str) -> str:
    return (
        f"# Scoped Local Rules ({subdir_rel}/ — {tool_file})\n\n"
        f"> **Tier:** Subdirectory (More Local) — extends and overrides repo-root rules when editing `{subdir_rel}/`.\n\n"
        f"## Directory Invariants\n"
        f"- {rule_text}\n"
        f"- Keep diffs strictly scoped to `{subdir_rel}/` unless `CONTRACT.yaml` explicitly authorizes cross-directory edits.\n"
        f"- Run relevant unit tests and zero-model checks before handing off.\n"
    )


def _write_generated_md(
    dst: Path,
    content: str,
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    base_dir: Path,
    report: dict[str, list[str]],
) -> None:
    if not dst.exists():
        report["installed"].append(str(dst))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8")
        return
    if mode == "skip":
        report["skipped"].append(str(dst))
        return
    if mode == "overwrite":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["overwritten"].append(str(dst))
        if not dry_run:
            dst.write_text(content, encoding="utf-8")
        return
    if mode == "merge":
        _backup_file(dst, backup_root, base_dir, dry_run, report["backed_up"])
        report["merged"].append(str(dst))
        if not dry_run:
            dst.write_text(_merge_markdown(dst.read_text(encoding="utf-8"), content), encoding="utf-8")


def _install_subdir_tier(
    dest: Path,
    tools: list[str],
    mode: InstallMode,
    dry_run: bool,
    backup_root: Path,
    report: dict[str, list[str]],
    custom_subdir: str | None = None,
    custom_rule: str | None = None,
) -> None:
    """Install 'More Local' subdirectory GEMINI.md / CLAUDE.md / AGENTS.md files."""
    import yaml

    tool_files = []
    if "antigravity" in tools:
        tool_files.append("GEMINI.md")
    if "claude-code" in tools:
        tool_files.append("CLAUDE.md")
    if "codex" in tools:
        tool_files.append("AGENTS.md")

    if custom_subdir:
        rule_map = {
            custom_subdir.strip("/"): custom_rule
            or f"Enforce strict typed contracts, zero PII in logs, and targeted regression tests inside `{custom_subdir}`."
        }
    else:
        spec_path = dest / "config/harness.yaml"
        if not spec_path.exists():
            spec_path = _ASSETS_ROOT / "config/harness.yaml"
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
        rule_map = spec.get("scoped_rules", {})

    for subdir_rel, rule_text in rule_map.items():
        for fname in tool_files:
            md = _render_subdir_rule_md(fname, subdir_rel, str(rule_text))
            _write_generated_md(dest / subdir_rel / fname, md, mode, dry_run, backup_root, dest, report)


def install_harness(
    tool: ToolChoice = "all",
    target: Path | None = None,
    global_install: bool = False,
    dry_run: bool = False,
    mode: InstallMode = "skip",
    tier: TierChoice = "repo",
    subdir: str | None = None,
    subdir_rule: str | None = None,
    personal_override: bool = False,
) -> dict[str, Any]:
    """Safely install, merge, or adopt v3.0 Production Agent Harnesses across Global, Repo, and Subdir tiers."""
    tools = ["antigravity", "claude-code", "codex"] if tool == "all" else [tool]
    effective_tier: TierChoice = "global" if (global_install and tier == "repo") else tier
    base_dir = Path.home() if effective_tier == "global" else (target or Path(".")).resolve()
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_root = base_dir / ".harness-backup" / ts

    existing = detect_existing_harness(base_dir)
    report: dict[str, list[str]] = {
        "installed": [],
        "merged": [],
        "skipped": [],
        "overwritten": [],
        "backed_up": [],
    }

    if mode == "adopt":
        return {
            "tool": tool,
            "tier": effective_tier,
            "mode": mode,
            "scope": "global" if effective_tier == "global" else str(base_dir),
            "dry_run": dry_run,
            "existing_harness": existing,
            "files_installed": 0,
            "files_merged": 0,
            "files_skipped": len(existing["detected_paths"]),
            "backups_created": 0,
            "message": (
                "Existing harness detected and preserved untouched."
                if existing["has_existing_harness"]
                else "No existing harness detected; run `harness-kit install --mode skip` or `--mode merge`."
            ),
        }

    # Tier 1: User Global (~/.gemini, ~/.claude, ~/.codex)
    if effective_tier == "global" or (effective_tier == "layered" and global_install):
        home = Path.home()
        if "antigravity" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/gemini/GEMINI.md", home / ".gemini/GEMINI.md", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent/rules", home / ".gemini/antigravity/rules", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent/skills", home / ".gemini/antigravity/skills", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent/hooks", home / ".gemini/antigravity/hooks", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/mcp_config.json", home / ".gemini/antigravity/mcp_config.json", mode, dry_run, backup_root, home, report)
        if "claude-code" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/claude-code/CLAUDE.md", home / ".claude/CLAUDE.md", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/claude-code/.claude/commands", home / ".claude/commands", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/claude-code/.claude/agents", home / ".claude/agents", mode, dry_run, backup_root, home, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent/hooks", home / ".claude/hooks", mode, dry_run, backup_root, home, report)
            # Install ~/.claude/settings.json with $HOME/.claude/hooks/... paths
            global_settings_raw = (_ASSETS_ROOT / "harnesses/claude-code/.claude/settings.json").read_text(encoding="utf-8")
            global_settings_raw = global_settings_raw.replace(".claude/hooks/", "$HOME/.claude/hooks/")
            gs_dst = home / ".claude/settings.json"
            if not gs_dst.exists():
                report["installed"].append(str(gs_dst))
                if not dry_run:
                    gs_dst.parent.mkdir(parents=True, exist_ok=True)
                    gs_dst.write_text(global_settings_raw, encoding="utf-8")
            elif mode == "merge":
                try:
                    merged_gs = _deep_merge_json(json.loads(gs_dst.read_text(encoding="utf-8")), json.loads(global_settings_raw))
                    _backup_file(gs_dst, backup_root, home, dry_run, report["backed_up"])
                    report["merged"].append(str(gs_dst))
                    if not dry_run:
                        gs_dst.write_text(json.dumps(merged_gs, indent=2) + "\n", encoding="utf-8")
                except json.JSONDecodeError:
                    report["skipped"].append(str(gs_dst))
            elif mode == "overwrite":
                _backup_file(gs_dst, backup_root, home, dry_run, report["backed_up"])
                report["overwritten"].append(str(gs_dst))
                if not dry_run:
                    gs_dst.write_text(global_settings_raw, encoding="utf-8")
            else:
                report["skipped"].append(str(gs_dst))
        if "codex" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/codex/AGENTS.md", home / ".codex/AGENTS.md", mode, dry_run, backup_root, home, report)

    # Tier 2: Repo Local (<repo>/)
    if effective_tier in ("repo", "layered"):
        dest = (target or Path(".")).resolve()
        if "antigravity" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/gemini/GEMINI.md", dest / "GEMINI.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent", dest / ".agent", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/mcp_config.json", dest / "mcp_config.json", mode, dry_run, backup_root, dest, report)
        if "claude-code" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/claude-code/CLAUDE.md", dest / "CLAUDE.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/claude-code/.claude", dest / ".claude", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/antigravity/.agent/hooks", dest / ".claude/hooks", mode, dry_run, backup_root, dest, report)
        if "codex" in tools:
            _copy_item(_ASSETS_ROOT / "harnesses/codex/AGENTS.md", dest / "AGENTS.md", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/codex/codex_verify.sh", dest / "codex_verify.sh", mode, dry_run, backup_root, dest, report)
            _copy_item(_ASSETS_ROOT / "harnesses/codex/start_problem.sh", dest / "start_problem.sh", mode, dry_run, backup_root, dest, report)
        _copy_item(_ASSETS_ROOT / "config/harness.yaml", dest / "config/harness.yaml", mode, dry_run, backup_root, dest, report)
        _copy_item(_ASSETS_ROOT / "harnesses/shared", dest / "harnesses/shared", mode, dry_run, backup_root, dest, report)
        _copy_item(_ASSETS_ROOT / "harnesses/templates", dest / "harnesses/templates", mode, dry_run, backup_root, dest, report)

        if not dry_run and (dest / "config/harness.yaml").exists():
            from agent_harness_kit.compiler import write_parity_manifest

            mp = dest / "harnesses/compiled_manifest.json"
            if not mp.exists() or mode == "overwrite":
                write_parity_manifest(dest)

        if personal_override:
            if "antigravity" in tools:
                _write_generated_md(
                    dest / "GEMINI.local.md",
                    "# Personal Local Overrides (Gitignored)\n- Local developer overrides for Antigravity / Gemini CLI.\n",
                    mode, dry_run, backup_root, dest, report,
                )
            if "claude-code" in tools:
                _write_generated_md(
                    dest / "CLAUDE.local.md",
                    "# Personal Local Overrides (Gitignored)\n- Add local sandbox URLs, personal preferences, or temporary debugging notes here.\n",
                    mode, dry_run, backup_root, dest, report,
                )
            if "codex" in tools:
                _write_generated_md(
                    dest / "AGENTS.override.md",
                    "# Personal Local Overrides (Gitignored)\n- Local developer overrides for OpenAI Codex; takes precedence over AGENTS.md.\n",
                    mode, dry_run, backup_root, dest, report,
                )

    # Tier 3: Subdirectory ("More Local" — <repo>/src/, <repo>/evals/, <repo>/config/, or custom --subdir)
    if effective_tier in ("subdir", "layered"):
        dest = (target or Path(".")).resolve()
        _install_subdir_tier(dest, tools, mode, dry_run, backup_root, report, custom_subdir=subdir, custom_rule=subdir_rule)

    return {
        "tool": tool,
        "tier": effective_tier,
        "mode": mode,
        "scope": "global" if effective_tier == "global" else str((target or Path(".")).resolve()),
        "dry_run": dry_run,
        "existing_harness": existing,
        "files_installed": len(report["installed"]),
        "files_merged": len(report["merged"]),
        "files_skipped": len(report["skipped"]),
        "files_overwritten": len(report["overwritten"]),
        "backups_created": len(report["backed_up"]),
        "details": report,
    }

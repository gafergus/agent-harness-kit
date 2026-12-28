"""Comprehensive end-to-end tests for Agent Harness Kit across Antigravity, Claude Code, and Codex."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from agent_harness_kit.compiler import compile_repo_harness, run_doctor
from agent_harness_kit.installer import detect_existing_harness, install_harness


def test_fresh_install_all_passes_doctor_immediately(tmp_path: Path) -> None:
    rep = install_harness(tool="all", target=tmp_path, mode="skip")
    assert rep["files_installed"] >= 25
    assert rep["files_skipped"] == 0

    # Doctor must pass immediately after install (without requiring manual compile)
    doc = run_doctor(tmp_path, tool="all")
    assert doc["all_passed"] is True, doc["checks"]

    # Re-compiling also keeps doctor green
    manifest = compile_repo_harness(tmp_path, tool="all")
    assert len(manifest["compiled_files"]) == 3
    assert run_doctor(tmp_path, tool="all")["all_passed"] is True


def test_each_tool_standalone_install_and_runtime_execution(tmp_path: Path) -> None:
    # 1. Antigravity / Gemini CLI standalone
    ag_dir = tmp_path / "ag_repo"
    ag_dir.mkdir()
    install_harness(tool="antigravity", target=ag_dir, mode="skip")
    ag_doc = run_doctor(ag_dir, tool="antigravity")
    assert ag_doc["all_passed"] is True, ag_doc["checks"]
    assert not (ag_dir / "CLAUDE.md").exists()
    assert not (ag_dir / "AGENTS.md").exists()
    mcp_cfg = json.loads((ag_dir / "mcp_config.json").read_text(encoding="utf-8"))
    assert "mcpServers" in mcp_cfg and "git" in mcp_cfg["mcpServers"]

    # 2. Claude Code standalone (hooks resolved + executable against real JSON stdin)
    cc_dir = tmp_path / "cc_repo"
    cc_dir.mkdir()
    install_harness(tool="claude-code", target=cc_dir, mode="skip")
    cc_doc = run_doctor(cc_dir, tool="claude-code")
    assert cc_doc["all_passed"] is True, cc_doc["checks"]
    assert not (cc_dir / "GEMINI.md").exists()

    # Verify PreToolUse guard blocks destructive rm -rf via Claude Code JSON stdin
    guard = cc_dir / ".claude/hooks/destructive_and_holdout_guard.py"
    res_block = subprocess.run(
        [sys.executable, str(guard)],
        input=json.dumps({"tool_input": {"command": "rm -rf /"}}),
        text=True,
        capture_output=True,
        cwd=cc_dir,
    )
    assert res_block.returncode == 2
    res_ok = subprocess.run(
        [sys.executable, str(guard)],
        input=json.dumps({"tool_input": {"command": "pytest -q"}}),
        text=True,
        capture_output=True,
        cwd=cc_dir,
    )
    assert res_ok.returncode == 0

    # Verify PostToolUse PII scanner catches SSN via Claude Code JSON stdin
    leaky = cc_dir / "leak.txt"
    leaky.write_text("Customer SSN: 123-45-6789\n", encoding="utf-8")
    pii_hook = cc_dir / ".claude/hooks/pii_log_scanner_hook.py"
    res_pii = subprocess.run(
        [sys.executable, str(pii_hook)],
        input=json.dumps({"tool_input": {"file_path": str(leaky)}}),
        text=True,
        capture_output=True,
        cwd=cc_dir,
    )
    assert res_pii.returncode == 2

    # 3. OpenAI Codex standalone (start_problem.sh + codex_verify.sh run cleanly!)
    cx_dir = tmp_path / "cx_repo"
    cx_dir.mkdir()
    install_harness(tool="codex", target=cx_dir, mode="skip")
    cx_doc = run_doctor(cx_dir, tool="codex")
    assert cx_doc["all_passed"] is True, cx_doc["checks"]
    assert not (cx_dir / "CLAUDE.md").exists()

    res_start = subprocess.run(
        ["bash", str(cx_dir / "start_problem.sh"), "runs/test_task"],
        text=True,
        capture_output=True,
        cwd=cx_dir,
    )
    assert res_start.returncode == 0, res_start.stderr
    assert (cx_dir / "runs/test_task/CONTRACT.yaml").is_file()
    assert (cx_dir / "runs/test_task/TASK_STATE.yaml").is_file()

    import os

    env = dict(os.environ)
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    res_verify = subprocess.run(
        ["bash", str(cx_dir / "codex_verify.sh")],
        text=True,
        capture_output=True,
        cwd=cx_dir,
        env=env,
    )
    assert res_verify.returncode == 0, res_verify.stderr
    assert "ALL GATES PASSED" in res_verify.stdout


def test_global_tier_install_all_three_tools(tmp_path: Path, monkeypatch) -> None:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setattr(Path, "home", lambda: fake_home)

    rep = install_harness(tool="all", tier="global", mode="skip")
    assert rep["tier"] == "global"
    assert (fake_home / ".gemini/GEMINI.md").is_file()
    assert (fake_home / ".gemini/antigravity/mcp_config.json").is_file()
    assert (fake_home / ".gemini/antigravity/rules").is_dir()
    assert (fake_home / ".gemini/antigravity/skills").is_dir()
    assert (fake_home / ".gemini/antigravity/hooks").is_dir()

    assert (fake_home / ".claude/CLAUDE.md").is_file()
    assert (fake_home / ".claude/agents").is_dir()
    assert (fake_home / ".claude/commands").is_dir()
    assert (fake_home / ".claude/hooks/destructive_and_holdout_guard.py").is_file()
    g_settings = (fake_home / ".claude/settings.json").read_text(encoding="utf-8")
    assert "$HOME/.claude/hooks/destructive_and_holdout_guard.py" in g_settings

    assert (fake_home / ".codex/AGENTS.md").is_file()


def test_adopt_mode_never_touches_existing_harness(tmp_path: Path) -> None:
    (tmp_path / "GEMINI.md").write_text("# Existing Gemini Harness\nKeep me intact.\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("# Existing Claude Harness\n", encoding="utf-8")

    detected = detect_existing_harness(tmp_path)
    assert detected["has_existing_harness"] is True
    assert "GEMINI.md" in detected["detected_paths"]

    adopted = install_harness(tool="all", target=tmp_path, mode="adopt")
    assert adopted["files_installed"] == 0
    assert adopted["files_merged"] == 0
    assert (tmp_path / "GEMINI.md").read_text(encoding="utf-8") == "# Existing Gemini Harness\nKeep me intact.\n"
    assert not (tmp_path / "AGENTS.md").exists()


def test_skip_and_merge_modes_preserve_user_customizations(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text("# Custom Team Rules\nNEVER touch billing.\n", encoding="utf-8")
    (tmp_path / ".claude").mkdir(parents=True)
    (tmp_path / ".claude/settings.json").write_text(
        json.dumps({"teamOwner": "platform", "permissions": {"deny": ["Read(**/vault/**)"]}}, indent=2),
        encoding="utf-8",
    )

    s = install_harness(tool="claude-code", target=tmp_path, mode="skip")
    assert s["files_skipped"] >= 2
    assert "BEGIN:HARNESS-ENGINEERING-V3" not in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")

    m = install_harness(tool="claude-code", target=tmp_path, mode="merge")
    assert m["files_merged"] >= 2
    assert m["backups_created"] >= 2
    claude_md = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert "NEVER touch billing." in claude_md
    assert "BEGIN:HARNESS-ENGINEERING-V3" in claude_md

    merged_settings = json.loads((tmp_path / ".claude/settings.json").read_text(encoding="utf-8"))
    assert merged_settings["teamOwner"] == "platform"
    assert "Read(**/vault/**)" in merged_settings["permissions"]["deny"]
    assert "Read(**/.env)" in merged_settings["permissions"]["deny"]

    # Second merge is strictly idempotent
    install_harness(tool="claude-code", target=tmp_path, mode="merge")
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").count("BEGIN:HARNESS-ENGINEERING-V3") == 1


def test_layered_and_custom_subdir_tiers(tmp_path: Path) -> None:
    rep = install_harness(tool="all", target=tmp_path, tier="layered", personal_override=True)
    assert rep["tier"] == "layered"
    assert (tmp_path / "GEMINI.md").exists()
    assert (tmp_path / "GEMINI.local.md").exists()
    assert (tmp_path / "src/GEMINI.md").exists()
    assert (tmp_path / "src/CLAUDE.md").exists()
    assert (tmp_path / "src/AGENTS.md").exists()
    assert (tmp_path / "evals/CLAUDE.md").exists()
    assert (tmp_path / "config/AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.local.md").exists()
    assert (tmp_path / "AGENTS.override.md").exists()

    sub = install_harness(
        tool="all",
        target=tmp_path,
        tier="subdir",
        subdir="services/payments",
        subdir_rule="Require idempotency keys on every charge.",
    )
    assert sub["files_installed"] == 3
    assert "idempotency keys" in (tmp_path / "services/payments/CLAUDE.md").read_text(encoding="utf-8")


def test_public_library_api_and_eval_gate_hook(tmp_path: Path) -> None:
    import agent_harness_kit

    assert hasattr(agent_harness_kit, "install_harness")
    assert hasattr(agent_harness_kit, "run_doctor")

    install_harness(tool="all", target=tmp_path, mode="skip")
    hook = tmp_path / ".agent/hooks/eval_gate_hook.py"
    assert hook.is_file()

    # Passes when not in experimental mode
    ok = subprocess.run([sys.executable, str(hook), str(tmp_path)], capture_output=True, text=True)
    assert ok.returncode == 0

    # Blocks when experimental mode is active without pre-registered targets.json
    (tmp_path / ".sci-agent").mkdir()
    (tmp_path / ".sci-agent/project.json").write_text(json.dumps({"eval_mode": "experimental_12_step"}), encoding="utf-8")
    blocked = subprocess.run([sys.executable, str(hook), str(tmp_path)], capture_output=True, text=True)
    assert blocked.returncode == 2
    assert "targets.json is missing" in blocked.stderr


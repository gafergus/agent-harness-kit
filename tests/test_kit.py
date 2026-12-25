"""Comprehensive tests for Agent Harness Kit (skip, merge, adopt, overwrite, compile, doctor)."""

from __future__ import annotations

import json
from pathlib import Path

from agent_harness_kit.compiler import compile_repo_harness, run_doctor
from agent_harness_kit.installer import detect_existing_harness, install_harness


def test_fresh_install_compile_and_doctor(tmp_path: Path) -> None:
    rep = install_harness(tool="all", target=tmp_path, mode="skip")
    assert rep["files_installed"] >= 20
    assert rep["files_skipped"] == 0
    assert (tmp_path / "GEMINI.md").exists()
    assert (tmp_path / "CLAUDE.md").exists()
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "harnesses/templates/CONTRACT.yaml").exists()
    assert (tmp_path / "harnesses/templates/TASK_STATE.yaml").exists()

    manifest = compile_repo_harness(tmp_path)
    assert len(manifest["compiled_files"]) == 3

    doc = run_doctor(tmp_path)
    assert doc["all_passed"] is True
    assert doc["passed"] == doc["total"] == 12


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

    # 1. Default skip mode leaves existing files untouched
    s = install_harness(tool="claude-code", target=tmp_path, mode="skip")
    assert s["files_skipped"] >= 2
    assert "BEGIN:HARNESS-ENGINEERING-V3" not in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")

    # 2. Merge mode creates timestamped backup, appends idempotent marker block & deep-merges JSON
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

    # 3. Second merge is strictly idempotent
    install_harness(tool="claude-code", target=tmp_path, mode="merge")
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").count("BEGIN:HARNESS-ENGINEERING-V3") == 1


def test_layered_and_custom_subdir_tiers(tmp_path: Path) -> None:
    # Layered installs repo root + src/, evals/, config/ subdirectory harnesses + personal overrides
    rep = install_harness(tool="all", target=tmp_path, tier="layered", personal_override=True)
    assert rep["tier"] == "layered"
    assert (tmp_path / "GEMINI.md").exists()
    assert (tmp_path / "src/GEMINI.md").exists()
    assert (tmp_path / "src/CLAUDE.md").exists()
    assert (tmp_path / "src/AGENTS.md").exists()
    assert (tmp_path / "evals/CLAUDE.md").exists()
    assert (tmp_path / "config/AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.local.md").exists()
    assert (tmp_path / "AGENTS.override.md").exists()

    # Custom "more local" subdirectory tier
    sub = install_harness(
        tool="all",
        target=tmp_path,
        tier="subdir",
        subdir="services/payments",
        subdir_rule="Require idempotency keys on every charge.",
    )
    assert sub["files_installed"] == 3
    assert "idempotency keys" in (tmp_path / "services/payments/CLAUDE.md").read_text(encoding="utf-8")

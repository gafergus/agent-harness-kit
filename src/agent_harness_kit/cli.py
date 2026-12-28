"""CLI Entrypoint for `harness-kit` (install, adopt, compile, doctor)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent_harness_kit.compiler import compile_repo_harness, run_doctor
from agent_harness_kit.installer import install_harness


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="harness-kit",
        description="Safely install, merge, adopt, compile, and verify v3.0 Production Agent Harnesses.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_inst = sub.add_parser("install", help="Install or safely merge harness files across Global, Repo, or Subdir tiers.")
    p_inst.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")
    p_inst.add_argument("--target", type=Path, default=Path("."))
    p_inst.add_argument("--tier", choices=["global", "repo", "subdir", "layered"], default="repo", help="Precedence tier: global (~), repo (<repo>/), subdir (<repo>/<subdir>/), or layered (repo + all scoped subdirs).")
    p_inst.add_argument("--subdir", type=str, default=None, help="Custom subdirectory path for --tier subdir (e.g. services/payments).")
    p_inst.add_argument("--subdir-rule", type=str, default=None, help="Custom invariant rule text for --subdir.")
    p_inst.add_argument("--personal-override", action="store_true", help="Also scaffold gitignored CLAUDE.local.md / AGENTS.override.md.")
    p_inst.add_argument("--mode", choices=["skip", "merge", "adopt", "overwrite"], default="skip")
    p_inst.add_argument("--global", dest="global_install", action="store_true")
    p_inst.add_argument("--dry-run", action="store_true")

    p_adopt = sub.add_parser("adopt", help="Inspect & keep an existing repository harness untouched.")
    p_adopt.add_argument("--target", type=Path, default=Path("."))
    p_adopt.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")

    p_comp = sub.add_parser("compile", help="Compile config/harness.yaml into synced GEMINI.md, CLAUDE.md, and AGENTS.md.")
    p_comp.add_argument("--repo", type=Path, default=Path("."))
    p_comp.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")

    p_doc = sub.add_parser("doctor", help="Audit repository for v3.0 harness pillars and SHA-256 parity.")
    p_doc.add_argument("--repo", type=Path, default=Path("."))
    p_doc.add_argument("--tool", choices=["antigravity", "claude-code", "codex", "all"], default="all")

    args = parser.parse_args()
    if args.command == "install":
        res = install_harness(
            tool=args.tool,
            target=args.target,
            global_install=args.global_install,
            dry_run=args.dry_run,
            mode=args.mode,
            tier=args.tier,
            subdir=args.subdir,
            subdir_rule=args.subdir_rule,
            personal_override=args.personal_override,
        )
        print(json.dumps(res, indent=2))
    elif args.command == "adopt":
        res = install_harness(tool=args.tool, target=args.target, mode="adopt")
        print(json.dumps(res, indent=2))
    elif args.command == "compile":
        res = compile_repo_harness(args.repo.resolve(), tool=args.tool)
        print(json.dumps(res, indent=2))
    elif args.command == "doctor":
        res = run_doctor(args.repo.resolve(), tool=args.tool)
        print(json.dumps(res, indent=2))
        if not res["all_passed"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()

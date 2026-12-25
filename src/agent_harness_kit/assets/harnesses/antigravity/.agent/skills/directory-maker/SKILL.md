---
name: directory-maker
description: Scaffold a complete production AI project directory pre-wired with GEMINI.md, CLAUDE.md, AGENTS.md, hooks, Makefile, and architecture skeleton.
---

# Skill: Directory Maker

Use this skill whenever starting a new AI or Entity Resolution project from scratch:

1. Classify the problem first (`deterministic`, `offline-compiled`, or `bounded-agentic`).
2. Run:
   ```bash
   python -m b2a.directory_maker --name <project-name> --pattern <pattern> --out <target-dir>
   ```
3. Immediately follow with the `evals-maker` skill to pre-register `config/targets.json` and seal the hold-out suite *before* writing prompts.

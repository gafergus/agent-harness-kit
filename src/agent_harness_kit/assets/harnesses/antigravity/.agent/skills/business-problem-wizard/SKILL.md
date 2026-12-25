---
name: business-problem-wizard
description: Entry-point skill for Gemini CLI and Google Antigravity that interviews the user about a business problem, syncs the official MCP directory, recommends architecture/agents/buy-in artifacts, and stamps out the full governed project directory.
---

# Skill: Business-Problem-to-Harness Wizard (Gemini / Antigravity)

Invoke this skill whenever a user starts a new AI or data engineering initiative:

1. Gather 5 inputs from the user: project name, business pain, `records_per_day`, `latency_budget_ms`, and `ambiguity_level` (`low`/`medium`/`high`).
2. Sync/query the Foundation MCP Directory (`python -m b2a.mcp_registry`) to surface relevant official provider MCPs with Tier 0/1/2 least-privilege classifications.
3. Run the Wizard CLI:
   - Blueprint preview: `b2a-start --name <name> --pain "<pain>" --records-per-day <N> --latency-ms <MS> --ambiguity <level>`
   - Full scaffold (repo + `SPEC.md` + `PLAN.md` + `ADR-0001.md` + `HANDOFF.md` + 4-suite evals + CI workflow): add `--out <target_dir>`.
4. Walk the user through the generated stakeholder buy-in artifact schedule (`BUY_IN_ARTIFACTS_GUIDE.md`) and `v0 -> v1 -> v2 -> v3` iteration loop.

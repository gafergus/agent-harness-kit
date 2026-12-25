---
name: mcp-discovery-and-wiring
description: Discover and recommend official foundation/provider MCP servers for a business problem, assign Tier 0/1/2 permission levels, and wire them cleanly into mcp_config.json / .mcp.json.
---

# Skill: MCP Discovery & Wiring (Foundation Provider Directory)

Use this skill whenever a new business problem needs external data, databases, browsers, or internal systems:

1. **Map Business Needs to Provider Directories:**
   - Check the **Foundation Provider Directories** first (official Anthropic MCP Registry, Google/Antigravity Marketplace, GitHub, Postgres, SQLite, Playwright) before writing a custom MCP server.
   - Reference `harnesses/shared/USEFUL_MCP_SERVERS.md` and `harnesses/shared/mcp_catalog.json`.
2. **Assign Least-Privilege Permission Tiers:**
   - **Tier 0 (Read-Only Auto-Approve):** `git`, read-only `sqlite`/`postgres`, `fetch` docs, deterministic read-only domain lookup MCPs.
   - **Tier 1 (Scoped Local Write):** Local workspace edits, test/eval runners, redacted episodic memory (`memory`).
   - **Tier 2 (Human-Gated Approval Required):** `github` PR merge/release, domain write/approval MCPs, authenticated `playwright`, production DB writes.
3. **Wire & Smoke-Test:**
   - Add only the minimal required servers to `mcp_config.json` (Antigravity) and `.mcp.json` (Claude Code).
   - Never hardcode API tokens — always use `${ENV_VAR}` placeholders.
   - Verify tool discovery (`tools/list`) before handing off to an implementer agent.

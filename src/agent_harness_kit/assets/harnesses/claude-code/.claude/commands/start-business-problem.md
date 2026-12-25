# /start-business-problem

Interactive Claude Code entrypoint for translating a new business problem into a governed Production Agent Harness.

1. Ask the user for:
   - Project name (e.g., `claims-adjudication`)
   - Core business pain & error-cost asymmetry
   - Expected volume (`records_per_day`) and latency SLA (`latency_budget_ms`)
   - Ambiguity level (`low` / `medium` / `high`) and data sources
   - Target output directory (optional — omit to preview the blueprint first)
2. Run the live MCP registry sync & Business-Problem-to-Harness Wizard:
   ```bash
   python -m b2a.mcp_registry --search <keywords>
   python -m b2a.wizard --name "<project>" --pain "<pain>" --records-per-day <N> --latency-ms <MS> --ambiguity <level> --out <dir>
   ```
3. Present the resulting architecture pattern, recommended coding + runtime agents, Tier 0/1/2 MCP servers, stakeholder buy-in artifact schedule (Pre-`v0`, Post-`v1`, Pre-Launch), and next iteration commands.

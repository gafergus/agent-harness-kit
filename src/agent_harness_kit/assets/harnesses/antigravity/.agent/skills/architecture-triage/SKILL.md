---
name: architecture-triage
description: Classify a business problem into Pure Deterministic, Offline-LLM-Compiled Hot Path, or Bounded Agentic architecture before writing code.
---

# Skill: Architecture Triage

1. Collect four metrics from stakeholders: `records_per_day`, `latency_budget_ms`, `ambiguity_level`, and `cost_of_false_action`.
2. If `records_per_day >= 1_000_000` or `latency_budget_ms <= 50`: forbid online LLM calls; design an offline LLM config compiler + deterministic/probabilistic hot path.
3. If ambiguity is high and multi-tool investigation is needed at manageable volume: design a bounded Multi-Agent Orchestrator with deterministic second-reading and add-back safety layers.
4. Write `config/targets.json` and commit it before building `v0`.

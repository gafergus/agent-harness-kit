# Multi-Agent Subagent Role Contracts

When decomposing a complex business workflow into specialist subagents, define explicit **ownership, allowed tools, and typed handoff schemas** for each role:

1. **Intake & Redaction Agent:** Sanitizes PII/secrets and flags prompt-injection steering *before* any LLM sees user text.
2. **Domain / Lookup Specialist Agent:** Queries internal master registries, read-only databases, or deterministic domain MCP servers.
3. **Risk & Compliance Specialist Agent:** Checks sanctions, fraud anomalies, duplicate ledgers, and policy limits.
4. **Policy Arbiter Agent:** Synthesizes specialist findings and runs deterministic second-reading + add-back enforcement.
5. **Audit & Memory Agent:** Commits hash-chained traces to immutable storage and indexes redacted takeaways into long-term episodic memory.

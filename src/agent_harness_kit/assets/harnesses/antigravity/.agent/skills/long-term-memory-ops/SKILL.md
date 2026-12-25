---
name: long-term-memory-ops
description: Connect agents to durable long-term storage (SQLite FTS5, Postgres+pgvector, S3/GCS audit archives) with PII redaction and provenance metadata.
---

# Skill: Long-Term Memory Operations

1. Never store raw PII or credentials in episodic memory or vector indexes — redact first.
2. Tag every stored memory with `entity_id`, `source_event_id`, `timestamp_utc`, and `policy_hash`.
3. Separate **mutable working memory** (session state) from **append-only audit logs** (SHA-256 hash-chained SQLite/JSONL) and **searchable episodic memory** (SQLite FTS5 / Postgres `pgvector`).

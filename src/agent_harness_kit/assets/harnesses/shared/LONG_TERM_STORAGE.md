# Connecting Agents to Long-Term Storage & Memory

Production agents fail when they treat the context window as a database. Separate storage into **four purpose-built tiers**:

| Storage Tier | Recommended Engine | What Lives Here | Access Pattern |
| :--- | :--- | :--- | :--- |
| **1. Short-Term Session State** | Redis / In-Memory State Machine | Current multi-agent handoff state, tool budgets, retries | Key-value (<5 ms), TTL-expiring |
| **2. Searchable Episodic Memory** | **SQLite FTS5** (local) or **Postgres + `pgvector`** (prod) | Redacted past decisions, vendor/patient entity notes, human overrides | Hybrid lexical + semantic retrieval (`src/b2a/memory_store.py`) |
| **3. Immutable Audit & Eval Ledger** | Append-only **SHA-256 Hash-Chained JSONL + SQLite / S3 Object Lock** | `shown`, `raw`, tool traces, policy hashes, eval trails | Write-once, cryptographically verifiable, replayable |
| **4. Analytical Eval Warehouse** | **DuckDB / Parquet** on S3/GCS | Longitudinal `pass^k`, latency, token cost, drift & override trends | Columnar SQL over millions of historical runs |

## Working Reference Implementation
This repo includes a zero-dependency **SQLite + FTS5 Long-Term Memory Store** in [`src/b2a/memory_store.py`](../../src/b2a/memory_store.py) demonstrating how any agent writes redacted episodic memories with provenance tags and retrieves relevant historical context across sessions.

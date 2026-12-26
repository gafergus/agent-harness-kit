# Agent Harness Kit (`harness-kit`)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Install with uv](https://img.shields.io/badge/install-uv_%7C_uvx-5c2d91.svg)](#install-with-uv-recommended)
[![Tools: Antigravity · Claude Code · Codex](https://img.shields.io/badge/tools-Antigravity_%7C_Claude_Code_%7C_Codex-blueviolet.svg)](#quickstart)
[![Safe Modes: Skip · Merge · Adopt](https://img.shields.io/badge/safe_install-skip_%7C_merge_%7C_adopt-brightgreen.svg)](#safe-conflict-modes)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> **One-purpose, zero-bloat CLI to safely add v3.0 Production Agent Harnesses to any existing repository, without ever overwriting, corrupting, or fighting an existing harness.**

Works natively for **Google Antigravity / Gemini CLI (`GEMINI.md`, `.agent/`, `mcp_config.json`)**, **Claude Code (`CLAUDE.md`, `.claude/`)**, and **OpenAI Codex (`AGENTS.md`, `codex_verify.sh`)** from one single source of truth (`config/harness.yaml`).

---

## Install with `uv` (Recommended)

`agent-harness-kit` ships with a PEP 621 `pyproject.toml` configured for instant **`uv`** and **`uvx`** installation (including all bundled `.agent/` and `.claude/` template assets).

```bash
# Option A: Clone & sync locally with uv (reproducible via uv.lock)
git clone https://github.com/gafergus/agent-harness-kit.git
cd agent-harness-kit
uv sync
uv run harness-kit install --target /path/to/your-repo --mode merge --dry-run
uv run pytest -v

# Option B: Install globally as a standalone CLI tool with uv
uv tool install git+https://github.com/gafergus/agent-harness-kit.git

# Option C: Run once with zero install via uvx
uvx --from git+https://github.com/gafergus/agent-harness-kit.git \
  harness-kit install --target /path/to/your-repo --mode merge --dry-run

# Option D: Add as a dependency to an existing uv-managed project
uv add git+https://github.com/gafergus/agent-harness-kit.git
```

*(Classic `pip` also works: `pip install "git+https://github.com/gafergus/agent-harness-kit.git"`.)*

---

## Safe Conflict Modes

| Mode | What It Does on Existing Repositories | Touches Existing Files? | Automatic Backup? |
| :--- | :--- | :---: | :---: |
| **`--mode skip`** *(default)* | Installs only missing harness files; leaves every existing `CLAUDE.md`, `GEMINI.md`, `AGENTS.md`, hook, or MCP config untouched. | **No** | N/A |
| **`--mode merge`** | Appends an idempotent managed block (`<!-- BEGIN:HARNESS-ENGINEERING-V3 -->`) to existing Markdown files and **deep-merges** JSON configs (`.claude/settings.json`, `mcp_config.json`) without deleting user settings. | **Safely merged** | **Yes** (`.harness-backup/`) |
| **`--mode adopt`** | Detects & keeps your repository's existing harness completely untouched; prints an adoption & v3.0 gap report. | **No** | N/A |
| **`--mode overwrite`** | Explicit force-replace with compiled v3.0 harness files. | Yes | **Yes** (`.harness-backup/`) |

---

## Quickstart

```bash
# 1. Preview what will be added/merged/skipped (zero writes):
harness-kit install --target /path/to/your-repo --mode merge --dry-run

# 2. Safely add missing files without touching existing harness files (default):
harness-kit install --target /path/to/your-repo --mode skip

# 3. Non-destructively merge into existing CLAUDE.md / GEMINI.md / settings.json / mcp_config.json:
harness-kit install --target /path/to/your-repo --mode merge

# 4. Keep & use an existing harness untouched (audit only):
harness-kit adopt --target /path/to/your-repo

# 5. Recompile synced GEMINI.md / CLAUDE.md / AGENTS.md after editing config/harness.yaml:
harness-kit compile --repo /path/to/your-repo

# 6. Run the 12-check v3.0 Harness Doctor (including SHA-256 semantic parity):
harness-kit doctor --repo /path/to/your-repo

# 7. Full 3-Tier Layered Install (Repo Local + src/, evals/, config/ More-Local Subdirs + Personal Overrides):
harness-kit install --target /path/to/your-repo --tier layered --personal-override

# 8. Target a custom "More Local" subdirectory with its own strict invariant:
harness-kit install --target /path/to/your-repo --tier subdir --subdir services/payments \
  --subdir-rule "Never log raw PAN/CVV; require idempotency keys on all charges."
```

---

## 3-Tier Precedence Model (System -> User Global -> Repo Local -> Subdirectory)

| Tier | Google Antigravity / Gemini CLI | Claude Code | OpenAI Codex | Managed By |
| :--- | :--- | :--- | :--- | :--- |
| **System / Org** | `/Library/Application Support/GeminiCli/settings.json` *(macOS)* / `/etc/gemini-cli/` *(Linux)* / Workspace Admin | `/Library/Application Support/ClaudeCode/CLAUDE.md` *(macOS)* / `/etc/claude-code/` *(Linux)* | `/etc/codex/config.toml` & `requirements.toml` | IT / MDM (`sudo`) |
| **1. User Global (`--tier global`)** | `~/.gemini/GEMINI.md`, `~/.gemini/antigravity/{rules,skills,hooks}` | `~/.claude/CLAUDE.md`, `~/.claude/{agents,commands}` | `~/.codex/AGENTS.md` | `harness-kit` |
| **2. Repo Local (`--tier repo`)** | `<repo>/GEMINI.md`, `.agent/`, `mcp_config.json` | `<repo>/CLAUDE.md`, `.claude/settings.json` *(+ `CLAUDE.local.md`)* | `<repo>/AGENTS.md` *(+ `AGENTS.override.md`)* | `harness-kit` |
| **3. Subdirectory (`--tier subdir`)** | `<repo>/<subdir>/GEMINI.md` | `<repo>/<subdir>/CLAUDE.md` | `<repo>/<subdir>/AGENTS.md` | `harness-kit` |

---

## What's Inside v3.0

- **Machine-Readable Task Contracts & State:** `harnesses/templates/CONTRACT.yaml` (immutable requirements vs. mutable working hypotheses + 4 explicit terminal states: `SUCCESS | BLOCKED | BUDGET_EXHAUSTED | STALLED`), `TASK_STATE.yaml` (tracks **rejected hypotheses + evidence** so restarted agents never repeat dead ends), `HANDOFF_PACKAGE.yaml`, and `REJECTION_RETURN.yaml`.
- **Structured Tool-Failure Taxonomy:** Distinguishes `environment_failure`, `application_failure`, `policy_block`, and `pass` so agents never rewrite good code when a test DB/port fails to start.
- **Reconciliation Recovery & Approval Packets:** `Planned -> Submitted -> Outcome_Unknown -> Confirmed` external action rules, artifact-bound verification (`verified_commit_sha`), and evidence-backed Tier-2 human Approval Packets.
- **Single-Source-of-Truth Compiler (`config/harness.yaml`):** Edit once, compile cleanly to Antigravity, Claude Code, and Codex with zero drift.

---

## License

MIT License. Copyright (c) 2026 Glen Ferguson.

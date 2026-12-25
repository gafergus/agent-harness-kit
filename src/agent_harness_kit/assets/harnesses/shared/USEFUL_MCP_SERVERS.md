# Generally Useful MCP Servers for Production Engineering Harnesses

Beyond your own custom domain MCP servers, a Production Agent Harness connects coding and operations agents to a curated set of general-purpose foundation MCP servers:

| Category | MCP Server | Package / Command | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Code & VCS** | `github` | `npx -y @modelcontextprotocol/server-github` | PR reviews, issue triage, release automation, CI status |
| **Code & VCS** | `git` | `uvx mcp-server-git` | Local diff inspection, blame, commit history analysis |
| **Long-Term Storage** | `postgres` | `npx -y @modelcontextprotocol/server-postgres` | Read-only SQL analytics, `pgvector` semantic memory queries |
| **Long-Term Storage** | `sqlite` | `uvx mcp-server-sqlite` | Local audit ledger inspection, FTS5 episodic memory, eval history |
| **Knowledge Graph** | `memory` | `npx -y @modelcontextprotocol/server-memory` | Cross-session entity/decision graph persistence |
| **Web & Docs** | `fetch` | `uvx mcp-server-fetch` | Pulling live API specs, RFCs, and regulatory bulletins |
| **Browser / QA** | `playwright` | `npx -y @playwright/mcp@latest` | End-to-end web UI verification, visual regression testing |
| **Reasoning** | `sequential-thinking` | `npx -y @modelcontextprotocol/server-sequential-thinking` | Structured multi-step decomposition on complex refactors |
| **Custom Domain** | `your-domain-service-mcp` | `python -m your_package.mcp_server` | Governed single point of access for your own domain engine or agent |

See [`mcp_catalog.json`](mcp_catalog.json) for the copy-paste JSON configuration.

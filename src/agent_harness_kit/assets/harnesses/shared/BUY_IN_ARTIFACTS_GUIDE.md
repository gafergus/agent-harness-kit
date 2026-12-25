# When to Build Stakeholder Buy-In Artifacts & Interactive Webpages

Technical perfection fails if finance, legal, compliance, or operations leadership cannot *see* how the system behaves on their real edge cases. Build buy-in artifacts at **three deliberate inflection points**—never waste weeks polishing a UI before `v0` is validated:

| Stage | Stakeholder Audience | Artifact / Webpage to Build | Time Box | Goal (What It Unlocks) |
| :--- | :--- | :--- | :---: | :--- |
| **Pre-`v0` (Discovery)** | Ops Leads & Product | **1-Page `SPEC.md` + Clickable Static HTML Mockup** (zero backend, sample edge cases) | 2–4 hours | Lock `config/targets.json` & edge-case taxonomy before writing code |
| **Post-`v1` (Proof of Value)** | VP Engineering & Business Sponsor | **Live Interactive Web Console + 30-sec Demo Video (`web_demo.mp4` / `web_demo.gif`)** showing side-by-side `v0` Baseline vs. `v1` on real messy inputs | 0.5–1 day | Unlock **Pilot budget** & shadow-mode access to production feeds |
| **Pre-Launch (`v2`/`v3`)** | Legal, InfoSec, Audit & Executive Sponsor | **Launch Readiness Package:** McNemar paired scorecard, 84-case Safety Ablation table, `pass^5` reliability proof, SHA-256 Audit Chain verification, and 1-command Rollback Plan | 0.5 day | Unlock **Production Launch (`LAUNCH`)** sign-off |

## Rule of Thumb
- **Do NOT** build a full React/frontend framework during `v0`. A single self-contained FastAPI HTML/JS console takes <150 lines, runs locally in 1 command (`make serve-web`), and lets non-technical stakeholders test their nastiest edge cases live.

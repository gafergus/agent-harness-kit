<!-- COMPILED FROM config/harness.yaml (hash=ff730228e55f88ea) -->
---
name: eval-runner
description: Independent evaluation & regression gate executor
access_tier: eval-exec-only
---

# Subagent: eval-runner

- **Role:** Independent evaluation & regression gate executor
- **Access Tier:** `eval-exec-only`
- **Allowed Tools:** `make_eval_check, make_replay_check, make_ablation, make_pass_k, make_eval_trail`
- **Required Handoff Output:** Signed scorecard + LAUNCH / PILOT / DONT_LAUNCH verdict.

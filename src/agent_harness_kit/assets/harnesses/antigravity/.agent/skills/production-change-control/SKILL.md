---
name: production-change-control
description: Safely modify prompts, models, or deterministic policy code in production using zero-model replay, shadow mode, canary rollout, and override pinning.
---

# Skill: Production Change Control

1. Never change both model/prompt AND deterministic policy code in the same PR.
2. For policy-code changes: run `make replay-check` on saved `raw` model outputs to verify exact code-only delta.
3. For prompt/model changes: bump `prompt_version`, run `make eval-check`, `make ablation`, and `make pass-k` ($k \ge 5$).
4. Deploy in shadow mode before canary (5% -> 25% -> 100%).
5. Promote every production human override into the `pinned` regression suite.

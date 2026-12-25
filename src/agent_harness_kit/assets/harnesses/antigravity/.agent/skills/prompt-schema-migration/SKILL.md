---
name: prompt-schema-migration
description: Safely upgrade model versions, prompt templates, or structured output schemas without breaking downstream consumers or replayability.
---

# Skill: Prompt & Schema Migration

1. Bump `prompt_version` or `model_name` in `config/policy.yaml` — never overwrite an active version in place.
2. Keep backward-compatible fields on typed output schemas for at least one release cycle.
3. Run `make eval-check`, `make ablation`, and `make pass-k` ($k \ge 5$) on the new version.
4. Deploy in shadow mode alongside the previous version and compare paired decisions before switching live traffic.

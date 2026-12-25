---
name: evals-maker
description: Generate a pre-registered 4-suite experimental eval harness (working, pinned, attacks, SHA-256 sealed holdout), targets.json, and runner.py before building.
---

# Skill: Evals Maker

Use this skill at Step 0 of any project (before writing prompts or tuning models):

1. Run:
   ```bash
   python -m b2a.evals_maker --domain <domain-name> --out <target-dir> --min-accuracy 0.95
   ```
2. Commit `config/targets.json` and `evals/suites/holdout_seal.sha256` before any model runs exist.
3. Verify the seal and runner immediately via `python evals/runner.py --mode eval-check`.

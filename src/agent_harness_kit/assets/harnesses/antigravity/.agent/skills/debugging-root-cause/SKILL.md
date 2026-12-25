---
name: debugging-root-cause
description: Anti-doom-loop debugging protocol triggered after 3 consecutive test/eval failures: stop patching, isolate root cause, fix minimally, and pin a regression test.
---

# Skill: Debugging & Root-Cause Analysis (Anti-Doom-Loop)

Triggered automatically when the same test or eval fails **3 times in a row**:

1. **Stop Patching:** Do not make a 4th speculative edit.
2. **Isolate the Layer:** Run `make replay-check` to separate deterministic policy-code defects from model/prompt variance.
3. **Minimal Reproduction:** Write a 10-line failing unit test that reproduces the exact defect deterministically.
4. **Fix & Verify:** Apply the smallest root-cause fix, re-run `make test && make eval-check`.
5. **Pin Permanently:** Add the failure case to `evals/suites/pinned.jsonl` and log the root cause in `evals/EXPERIMENTS.md`.

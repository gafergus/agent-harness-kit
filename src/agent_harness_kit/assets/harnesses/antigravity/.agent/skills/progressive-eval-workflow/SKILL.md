---
name: progressive-eval-workflow
description: Execute a disciplined one-change-at-a-time progressive improvement loop with pre-registered targets, replay checks, safety ablation, and pass^k reliability gates.
---

# Progressive Eval Workflow Skill (Google Antigravity)

Follow this exact sequence whenever proposing or implementing a change to an LLM or Entity Resolution system:

1. **Baseline Snapshot:** Run `make eval` and record baseline accuracy, missed mandatory holds, and McNemar p-value vs. the deterministic baseline.
2. **Isolate One Change:** Edit either the prompt/model OR deterministic policy code—never both in the same experiment.
3. **Zero-Model Replay (if code changed):** Run `make replay-check` to verify the exact delta caused by code alone.
4. **Regression Gate:** Run `make eval-check`. If any pinned failure regresses, stop and fix before proceeding.
5. **Safety & Reliability Gate:** Run `make ablation` (must keep 100% of mandatory holds across fooled-model attacks) and `make pass-k` (must maintain `pass^k = 1.0` on mandatory holds).
6. **Audit Chain Verification:** Run `make eval-trail` to confirm cryptographic chain integrity and zero PII leaks.
7. **Pin New Failures:** Any newly discovered failure ruled to be the system's fault must be added to the `pinned` regression suite before closing the task.

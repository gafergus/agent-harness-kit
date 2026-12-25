---
name: incident-to-pinned-eval
description: Convert any production incident or human analyst override into a redacted, permanent regression test in evals/suites/pinned.jsonl.
---

# Skill: Incident-to-Pinned-Eval Promotion

1. Export the redacted event (`shown`, `raw`, `rules_fired`) from the immutable SHA-256 audit ledger.
2. Verify zero PII remains (`pii_log_scanner_hook.py`).
3. Attribute where the failure first diverged (`MODEL`, `POLICY_CODE`, or `MISSING_TOOL`).
4. Append the case to `evals/suites/pinned.jsonl`, fix the defect, and confirm `make eval-check` passes with 0 regressions.

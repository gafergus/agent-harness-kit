---
name: pr-review-security-audit
description: Adversarial read-only PR review checking PII/secret leaks, prompt-injection surfaces, untrusted-data boundaries, and eval regressions.
---

# Skill: Adversarial PR Review & Security Audit

Run this skill as the `adversarial-reviewer` subagent (read-only) before merging any PR:

1. **Untrusted Data Check:** Verify all external inputs (emails, web fetches, invoices, GitHub issues) are treated strictly as data—never concatenated into system prompts without delimiters and steering checks.
2. **PII & Secret Hygiene:** Run `pii_log_scanner_hook.py` across diffs and verify zero `.env` or raw credential exposures.
3. **Safety Invariants:** Confirm no defense-in-depth layer (`enable_pii_redaction`, `enable_second_reading`, `enable_add_back`) was weakened or bypassed.
4. **Eval Parity:** Verify `config/targets.json` was NOT edited to pass a failing run, and `make eval-check` + `make ablation` pass.

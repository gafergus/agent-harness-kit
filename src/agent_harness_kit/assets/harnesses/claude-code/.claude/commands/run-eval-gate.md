# /run-eval-gate

Run the full pre-registered experimental evaluation gate and summarize the launch verdict:

1. Execute `make test`
2. Execute `make eval-check`
3. Execute `make replay-check`
4. Execute `make ablation`
5. Execute `make pass-k`
6. Execute `make eval-trail`

Report a concise table showing:
- Working Set & Pinned Regression status
- Sealed Hold-Out vs. Baseline Router (with McNemar p-value)
- Safety Ablation score (must be 84/84 with all layers active)
- `pass^5` hold reliability (must be 100%)
- Hash-chain & PII scan status
- Final Decision Rule Verdict (`LAUNCH` / `PILOT` / `DONT_LAUNCH`)

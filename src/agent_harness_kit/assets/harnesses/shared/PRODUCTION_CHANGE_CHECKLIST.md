# Production Change Control Checklist

- [ ] Isolated change: Either prompt/model OR policy code changed—not both.
- [ ] `config/targets.json` unchanged after seeing hold-out results.
- [ ] `make test` passes (exit 0).
- [ ] `make replay-check` passes at 100% (or exact expected code diff documented).
- [ ] `make ablation` keeps 100% of mandatory holds with full safety stack active.
- [ ] `make pass-k` maintains `pass^k = 1.0` on mandatory holds.
- [ ] `make eval-trail` confirms `valid: true` and `pii_leak_entries: 0`.
- [ ] Shadow/canary rollout plan and 1-command Git rollback verified.

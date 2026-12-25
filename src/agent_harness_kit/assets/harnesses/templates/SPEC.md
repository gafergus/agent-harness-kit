# SPEC.md — Problem Definition & Edge-Case Register

## 1. Business Problem & Dollar / Operational Impact
- **Problem:** <Describe the concrete operational bottleneck>
- **Volume & Latency:** `<records_per_day>` records/day | `<latency_budget_ms>` ms SLA
- **Recommended Pattern:** `<PURE_DETERMINISTIC | OFFLINE_LLM_COMPILED | BOUNDED_AGENTIC>`

## 2. Asymmetric Cost Matrix
| Error Type | Business Consequence | Mitigation Strategy |
| :--- | :--- | :--- |
| False Positive (extra review) | Low (~5 min analyst time) | Acceptable within queue SLA |
| False Negative (missed risk / overlay) | Catastrophic (fraud / clinical / regulatory) | Deterministic second-reading + add-back |

## 3. Real Edge Cases Discovered During Shadowing
1. <Edge case 1>
2. <Edge case 2>
3. <Edge case 3>

## 4. Pre-Registered Launch Gates
Locked in `config/targets.json` prior to any model run.

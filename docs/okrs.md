# OKRs

**Objective: every rupiah sold is visible in every report.**

| Key result | Baseline (synthetic) | Target | How it is measured |
|---|---|---|---|
| KR1. Orphan sales rate | 0.089% | below 0.01% | `orphan_sales` in `sql/reconciliation.sql` divided by total sales |
| KR2. Report gap per outlet-day | Rp 3,650,000 over 42 days | zero on 95% of days | `report_gap` grouped by outlet and day |
| KR3. Shows sold beyond capacity | 5 | 0 | `oversold_shows` |
| KR4. Vouchers redeemed more than once | 9 | 0 | `reused_vouchers` |
| KR5. Managers using the reconciliation view each trading day | 0% (not built) | 80% | view access log |

KR1 to KR4 are outcome metrics that a query can verify. KR5 is an adoption metric: it tells us whether a fix exists in practice, not just on paper.

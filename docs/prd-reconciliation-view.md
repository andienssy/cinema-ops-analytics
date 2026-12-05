# PRD: End-of-day reconciliation view

**Status:** draft for discussion  **Owner:** Product (APM track)  **Data:** synthetic, see [`data.js`](data.js)

## Problem
Two reports describe the same day at the counter. The **transaction report** lists every sale by date. The **cashier report** lists the sales tied to each cashier session. When they disagree, an outlet manager spends the end of the day hunting for the difference.

In six weeks of synthetic data across three outlets, **37 sales (0.09% of 41,654) belonged to no session**. Together they account for a **Rp 3,650,000 gap** between the two reports. Four kinds of problem showed up in total (see the dashboard).

## Users
| User | Job to be done |
|---|---|
| Cashier | Close the shift knowing every sale I made is counted. |
| Outlet manager | Sign off the day without opening two reports side by side. |
| Finance | Trust the daily total without re-checking the source. |

## Goals
1. Show, per outlet and day, whether the two reports agree, and list the sales causing any gap.
2. Let a manager resolve an orphan sale (attach it to a session) with an audit trail.
3. Run the reconciliation checks automatically every night.

## Non-goals
- Changing how sales are recorded at the POS (a separate proposal).
- Automatic correction of any amount without a human decision.

## Requirements
| ID | Priority | Requirement |
|---|---|---|
| R1 | P0 | Daily comparison of transaction report vs cashier report per outlet, with the gap in rupiah. |
| R2 | P0 | Drill-down from a gap to the individual sales behind it (sale id, time, amount). |
| R3 | P0 | Flag sales with a negative paid amount, reused vouchers and shows sold beyond capacity. |
| R4 | P1 | Resolve an orphan sale by attaching it to a session; record who did it and when. |
| R5 | P1 | Nightly job that runs `sql/reconciliation.sql` and emails managers when any check returns rows. |
| R6 | P2 | Export the day’s exceptions to CSV for finance. |

## Success metrics
| Metric | Baseline (synthetic) | Target |
|---|---|---|
| Orphan sales rate | 0.089% | below 0.01% |
| Reconciled revenue share | 99.914% | 99.99% |
| Days per outlet with a non-zero gap | not measured | below 5% |
| Manager time to close the day | not measured | down 30% (needs a time study) |

## Risks
- **Alert fatigue:** a nightly email that is always full gets ignored. Mitigation: only send when a check returns rows, group by outlet.
- **Fixing symptoms:** resolving orphan sales by hand hides the cause. Mitigation: track the orphan rate as a product metric so the root-cause fix stays on the roadmap.
- **Baselines are synthetic.** Real numbers must replace them before any commitment.

## Rollout
Pilot in one outlet for four weeks, then expand. See [`experiment-plan.md`](experiment-plan.md).

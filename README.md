# Cinema Ops Analytics

KPIs for a three-outlet cinema, plus **reconciliation checks that catch it when two reports stop agreeing**: SQL, tests, a live dashboard and the product documents around them (PRD, OKRs, metrics tree, experiment plan, roadmap).

**Live dashboard:** https://andienssy.github.io/cinema-ops-analytics/

![Dashboard](docs/assets/dashboard.png)

> All data is **synthetic**. Outlets, movies, cashiers and numbers are invented, and nothing comes from an employer. The problems it hunts for are patterns common in point-of-sale systems: sales missing from a report, amounts that go negative, reused vouchers, seats sold twice.

## What this project shows

| Skill | Where to look |
|---|---|
| **Data and SQL** | [`sql/kpis.sql`](sql/kpis.sql), [`sql/reconciliation.sql`](sql/reconciliation.sql) |
| **QA mindset** | [`tests/test_data_quality.py`](tests/test_data_quality.py): checks must find exactly what was planted, with no false positives |
| **Business analysis** | the reconciliation queries turn a vague complaint ("the reports don't match") into measurable rules |
| **Product management** | [PRD](docs/prd-reconciliation-view.md), [OKRs](docs/okrs.md), [metrics tree](docs/metrics-tree.md), [experiment plan](docs/experiment-plan.md), [roadmap](docs/roadmap.md) |
| **Communication** | the dashboard in [`docs/index.html`](docs/index.html), with no build step and no dependencies |

## The four planted problems

| Problem | Count | Check |
|---|---|---|
| Sales with no cashier session (the two reports disagree) | 37 | `orphan_sales`, `report_gap` |
| Negative paid amount (voucher worth more than the ticket) | 12 | `negative_paid` |
| Vouchers redeemed more than once | 9 | `reused_vouchers` |
| Shows sold beyond capacity | 5 | `oversold_shows` |

## Run it

Needs Python 3.9 or newer. There are no dependencies.

```bash
python src/generate.py     # builds data/cinema.db (about 42,000 synthetic sales)
python src/analyze.py      # runs the SQL and writes docs/data.js
python -m unittest discover -s tests -v
```

Open `docs/index.html` in a browser to see the dashboard. Change `SEED` or the `INJECT` counts in `src/generate.py`, rerun, and watch the tests and the dashboard follow.

## Layout

```
src/        generate.py (synthetic data), analyze.py (SQL runner)
sql/        kpis.sql, reconciliation.sql
tests/      test_data_quality.py
docs/       index.html (dashboard), data.js, PRD, OKRs, metrics tree, experiment plan, roadmap
.github/    CI: regenerates the data, runs the tests, checks the dashboard data is current
```

## Author

Andieni Dwi Syaputri, QA engineer moving toward business analysis and product. [LinkedIn](https://linkedin.com/in/andiensyaputri)

Released under the MIT License.

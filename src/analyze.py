"""Run the SQL files against data/cinema.db and write docs/data.js for the dashboard."""
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "cinema.db"


def load_queries(name):
    text = (ROOT / "sql" / name).read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def run(db, sql):
    cur = db.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def main():
    db = sqlite3.connect(DB)
    kpi = {k: run(db, q) for k, q in load_queries("kpis.sql").items()}
    rec = {k: run(db, q) for k, q in load_queries("reconciliation.sql").items()}
    sales_total = kpi["summary"][0]["sales"]
    dq = [
        {"key": "orphan_sales", "title": "Sales with no cashier session", "count": len(rec["orphan_sales"]),
         "value": sum(r["gross"] for r in rec["orphan_sales"]),
         "why": "They appear in the transaction report but not in the cashier report, so the two reports disagree."},
        {"key": "negative_paid", "title": "Negative paid amount", "count": len(rec["negative_paid"]),
         "value": -sum(r["paid_amount"] for r in rec["negative_paid"]),
         "why": "A voucher worth more than the ticket was not capped, which distorts end-of-day totals."},
        {"key": "reused_vouchers", "title": "Vouchers redeemed more than once", "count": len(rec["reused_vouchers"]),
         "value": None, "why": "Each reuse is revenue given away twice."},
        {"key": "oversold_shows", "title": "Shows sold beyond capacity", "count": len(rec["oversold_shows"]),
         "value": sum(r["sold"] - r["capacity"] for r in rec["oversold_shows"]),
         "why": "Seats were sold that do not exist: a customer will be turned away at the door."},
    ]
    problem_sales = len(rec["orphan_sales"]) + len(rec["negative_paid"])
    data = {
        "summary": kpi["summary"][0], "occupancy": kpi["occupancy"][0]["occupancy_pct"],
        "outlets": kpi["revenue_by_outlet"], "weeks": kpi["revenue_by_week"], "heatmap": kpi["heatmap_tickets"],
        "payments": kpi["payment_mix"], "movies": kpi["top_movies"], "dq": dq, "gap": rec["report_gap"],
        "dq_rate_pct": round(100 * problem_sales / sales_total, 3),
        "period": "5 Jan to 15 Feb 2026 (synthetic data)",
    }
    out = ROOT / "docs" / "data.js"
    out.write_text("window.DATA = " + json.dumps(data, indent=1) + ";\n")
    print(f"Wrote {out.relative_to(ROOT)}")
    for d in dq:
        print(f"  {d['title']}: {d['count']}")
    print("  report gap per outlet:", [(g['outlet'], g['gap']) for g in data["gap"]])


if __name__ == "__main__":
    main()

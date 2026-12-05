"""Tests for the data pipeline: the checks must find exactly what was injected, and nothing else."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import generate  # noqa: E402
from analyze import load_queries, run  # noqa: E402

REC = load_queries("reconciliation.sql")
KPI = load_queries("kpis.sql")


class DataQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.db = generate.build(Path(cls.dir.name) / "t.db")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.dir.cleanup()

    def rows(self, name, source=REC):
        return run(self.db, source[name])

    def test_finds_every_injected_orphan_sale(self):
        self.assertEqual(len(self.rows("orphan_sales")), generate.INJECT["orphan_sales"])

    def test_finds_every_negative_paid_amount(self):
        self.assertEqual(len(self.rows("negative_paid")), generate.INJECT["negative_paid"])

    def test_finds_every_reused_voucher(self):
        self.assertEqual(len(self.rows("reused_vouchers")), generate.INJECT["reused_vouchers"])

    def test_finds_every_oversold_show(self):
        self.assertEqual(len(self.rows("oversold_shows")), generate.INJECT["oversold_shows"])

    def test_report_gap_equals_the_value_of_orphan_sales(self):
        gap = sum(r["gap"] for r in self.rows("report_gap"))
        orphan = sum(r["gross"] for r in self.rows("orphan_sales"))
        self.assertEqual(gap, orphan)

    def test_every_sale_adds_up(self):
        self.assertEqual(self.rows("payment_does_not_add_up"), [])

    def test_no_false_positives_on_clean_sales(self):
        clean = self.db.execute("SELECT COUNT(*) FROM sales WHERE session_id IS NOT NULL AND paid_amount >= 0").fetchone()[0]
        total = self.db.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        flagged = generate.INJECT["orphan_sales"] + generate.INJECT["negative_paid"]
        self.assertEqual(clean, total - flagged)

    def test_occupancy_is_a_valid_percentage(self):
        pct = self.rows("occupancy", KPI)[0]["occupancy_pct"]
        self.assertTrue(0 < pct <= 100)

    def test_revenue_by_outlet_adds_up_to_total_revenue(self):
        total = self.rows("summary", KPI)[0]["revenue"]
        self.assertEqual(sum(r["revenue"] for r in self.rows("revenue_by_outlet", KPI)), total)

    def test_data_is_reproducible(self):
        with tempfile.TemporaryDirectory() as d:
            other = generate.build(Path(d) / "again.db")
            q = "SELECT SUM(gross), SUM(seats), COUNT(*) FROM sales"
            self.assertEqual(other.execute(q).fetchone(), self.db.execute(q).fetchone())
            other.close()


if __name__ == "__main__":
    unittest.main()

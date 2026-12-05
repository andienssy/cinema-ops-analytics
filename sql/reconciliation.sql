-- Data-quality and reconciliation checks. Each should return 0 rows (or a 0 gap) on healthy data.
-- They turn real-world defect patterns (reports that disagree, negative amounts, reused
-- vouchers, double-sold seats) into queries a team can run every night.

-- name: orphan_sales
-- Sales with no cashier session. They show in the transaction report (by date)
-- but not in the cashier report (by session), so the two reports disagree.
SELECT sale_id, show_id, sold_at, gross FROM sales WHERE session_id IS NULL;

-- name: negative_paid
-- A voucher worth more than the ticket drives the paid amount below zero.
SELECT sale_id, gross, voucher_paid, promo_paid, paid_amount
FROM sales WHERE paid_amount < 0;

-- name: reused_vouchers
-- One voucher code redeemed on more than one sale.
SELECT code, COUNT(DISTINCT sale_id) AS times_used
FROM sale_vouchers GROUP BY code HAVING COUNT(DISTINCT sale_id) > 1;

-- name: oversold_shows
-- More tickets sold than the studio has seats.
SELECT s.show_id, s.outlet, s.studio, s.show_date, s.show_time, s.capacity, SUM(a.seats) AS sold
FROM shows s JOIN sales a USING (show_id)
GROUP BY s.show_id HAVING SUM(a.seats) > s.capacity;

-- name: report_gap
-- Transaction report total minus cashier report total, per outlet.
-- The gap should equal the value of the orphan sales.
WITH tx AS (
  SELECT s.outlet, SUM(a.gross) AS total FROM sales a JOIN shows s USING (show_id) GROUP BY s.outlet),
cashier AS (
  SELECT x.outlet, SUM(a.gross) AS total FROM sales a JOIN sessions x USING (session_id) GROUP BY x.outlet)
SELECT tx.outlet, tx.total AS transaction_report, COALESCE(cashier.total, 0) AS cashier_report,
       tx.total - COALESCE(cashier.total, 0) AS gap
FROM tx LEFT JOIN cashier USING (outlet) ORDER BY tx.outlet;

-- name: payment_does_not_add_up
-- gross must equal voucher + promo + paid amount on every sale.
SELECT sale_id, gross, voucher_paid + promo_paid + paid_amount AS parts
FROM sales WHERE gross <> voucher_paid + promo_paid + paid_amount;

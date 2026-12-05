-- Business KPIs for the cinema dashboard. Each block starts with "-- name: <key>".
-- Money is in IDR. "Clean" sales exclude the data-quality problems found in reconciliation.sql.

-- name: summary
SELECT SUM(gross)                                   AS revenue,
       SUM(seats)                                   AS tickets,
       COUNT(*)                                     AS sales,
       ROUND(1.0 * SUM(gross) / SUM(seats))         AS avg_ticket_price,
       ROUND(100.0 * SUM(voucher_paid > 0) / COUNT(*), 1) AS voucher_rate_pct
FROM sales;

-- name: occupancy
WITH sold AS (SELECT show_id, SUM(seats) AS seats FROM sales GROUP BY show_id)
SELECT ROUND(100.0 * SUM(MIN(COALESCE(sold.seats, 0), s.capacity)) / SUM(s.capacity), 1) AS occupancy_pct
FROM shows s LEFT JOIN sold USING (show_id);

-- name: revenue_by_outlet
SELECT s.outlet, SUM(a.gross) AS revenue, SUM(a.seats) AS tickets
FROM sales a JOIN shows s USING (show_id)
GROUP BY s.outlet ORDER BY revenue DESC;

-- name: revenue_by_week
SELECT strftime('%Y-W%W', s.show_date) AS week, SUM(a.gross) AS revenue
FROM sales a JOIN shows s USING (show_id)
GROUP BY week ORDER BY week;

-- name: heatmap_tickets
-- tickets sold by weekday (0 = Sunday) and show start hour
SELECT CAST(strftime('%w', s.show_date) AS INTEGER) AS weekday,
       CAST(substr(s.show_time, 1, 2) AS INTEGER)   AS hour,
       SUM(a.seats)                                 AS tickets
FROM sales a JOIN shows s USING (show_id)
GROUP BY weekday, hour;

-- name: payment_mix
SELECT CASE WHEN voucher_paid > 0 THEN 'voucher + ' || payment_method
            WHEN promo_paid  > 0 THEN 'promo + '   || payment_method
            ELSE payment_method END AS method,
       COUNT(*) AS sales
FROM sales GROUP BY method ORDER BY sales DESC;

-- name: top_movies
SELECT s.movie, SUM(a.seats) AS tickets, SUM(a.gross) AS revenue
FROM sales a JOIN shows s USING (show_id)
GROUP BY s.movie ORDER BY tickets DESC LIMIT 8;

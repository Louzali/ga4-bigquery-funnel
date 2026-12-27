-- A step only counts when it happens after the previous one.
CREATE OR REPLACE VIEW funnel AS
WITH steps AS (
    SELECT device,
           COUNT(*) AS sessions,
           COUNT(*) FILTER (WHERE viewed_at IS NOT NULL) AS viewed,
           COUNT(*) FILTER (WHERE carted_at >= viewed_at) AS carted,
           COUNT(*) FILTER (WHERE checkout_at >= carted_at AND carted_at >= viewed_at) AS checkout,
           COUNT(*) FILTER (WHERE purchased_at >= checkout_at AND checkout_at >= carted_at AND carted_at >= viewed_at) AS purchased
    FROM sessions GROUP BY device
)
SELECT *, ROUND(100.0 * carted / viewed, 1) AS cart_pct, ROUND(100.0 * checkout / carted, 1) AS checkout_pct,
       ROUND(100.0 * purchased / checkout, 1) AS purchase_pct, ROUND(100.0 * purchased / sessions, 2) AS conversion_pct
FROM steps ORDER BY device;

CREATE OR REPLACE VIEW landing_pages AS
SELECT landing_page, COUNT(*) AS sessions, ROUND(100.0 * AVG(CASE WHEN page_views <= 1 THEN 1 ELSE 0 END), 1) AS single_page_pct,
       ROUND(100.0 * AVG(CASE WHEN purchased_at IS NOT NULL THEN 1 ELSE 0 END), 2) AS conversion_pct
FROM sessions GROUP BY landing_page ORDER BY sessions DESC;

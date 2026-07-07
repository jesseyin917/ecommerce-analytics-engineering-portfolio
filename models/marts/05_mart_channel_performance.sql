DROP TABLE IF EXISTS mart_channel_performance;

CREATE TABLE mart_channel_performance AS
SELECT
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) AS acquired_customers,
    COUNT(DISTINCT CASE WHEN o.status = 'completed' THEN o.customer_id END) AS purchasing_customers,
    COUNT(CASE WHEN o.status = 'completed' THEN o.order_id END) AS completed_orders,
    ROUND(SUM(CASE WHEN o.status = 'completed' THEN o.net_revenue ELSE 0 END), 2) AS net_revenue,
    ROUND(SUM(CASE WHEN o.status = 'completed' THEN o.gross_margin ELSE 0 END), 2) AS gross_margin,
    ROUND(SUM(CASE WHEN o.status = 'completed' THEN o.net_revenue ELSE 0 END) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS revenue_per_acquired_customer,
    ROUND(COUNT(DISTINCT CASE WHEN o.status = 'completed' THEN o.customer_id END) * 1.0 / NULLIF(COUNT(DISTINCT c.customer_id), 0), 3) AS purchaser_rate
FROM dim_customers c
LEFT JOIN fct_orders o
    ON c.customer_id = o.customer_id
GROUP BY c.acquisition_channel
ORDER BY net_revenue DESC;

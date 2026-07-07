DROP TABLE IF EXISTS fct_orders;

CREATE TABLE fct_orders AS
WITH item_summary AS (
    SELECT
        oi.order_id,
        COUNT(*) AS line_items,
        SUM(oi.quantity) AS units_sold,
        SUM(oi.gross_item_revenue) AS gross_revenue,
        SUM(oi.quantity * p.unit_cost) AS product_cost
    FROM stg_order_items oi
    INNER JOIN stg_products p
        ON oi.product_id = p.product_id
    GROUP BY oi.order_id
),
order_sequence AS (
    SELECT
        order_id,
        customer_id,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS customer_order_number
    FROM stg_orders
    WHERE status = 'completed'
)
SELECT
    o.order_id,
    o.customer_id,
    o.order_date,
    STRFTIME('%Y-%m-01', o.order_date) AS order_month,
    o.status,
    o.payment_method,
    o.marketing_channel,
    COALESCE(i.line_items, 0) AS line_items,
    COALESCE(i.units_sold, 0) AS units_sold,
    ROUND(COALESCE(i.gross_revenue, 0), 2) AS gross_revenue,
    ROUND(CASE WHEN o.status = 'completed' THEN COALESCE(i.gross_revenue, 0) ELSE 0 END, 2) AS net_revenue,
    ROUND(COALESCE(i.product_cost, 0), 2) AS product_cost,
    ROUND(CASE WHEN o.status = 'completed' THEN COALESCE(i.gross_revenue, 0) - COALESCE(i.product_cost, 0) ELSE 0 END, 2) AS gross_margin,
    CASE WHEN seq.customer_order_number = 1 THEN 'new_customer' ELSE 'returning_customer' END AS customer_order_type
FROM stg_orders o
LEFT JOIN item_summary i
    ON o.order_id = i.order_id
LEFT JOIN order_sequence seq
    ON o.order_id = seq.order_id;

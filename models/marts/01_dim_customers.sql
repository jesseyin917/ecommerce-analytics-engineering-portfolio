DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers AS
WITH first_order AS (
    SELECT
        customer_id,
        MIN(order_date) AS first_order_date
    FROM stg_orders
    WHERE status = 'completed'
    GROUP BY customer_id
),
customer_order_summary AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders,
        SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders,
        SUM(CASE WHEN status = 'refunded' THEN 1 ELSE 0 END) AS refunded_orders,
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
    FROM stg_orders
    GROUP BY customer_id
)
SELECT
    c.customer_id,
    c.signup_date,
    c.acquisition_channel,
    c.region,
    c.age_band,
    f.first_order_date,
    COALESCE(s.total_orders, 0) AS total_orders,
    COALESCE(s.completed_orders, 0) AS completed_orders,
    COALESCE(s.refunded_orders, 0) AS refunded_orders,
    COALESCE(s.cancelled_orders, 0) AS cancelled_orders,
    CASE
        WHEN COALESCE(s.completed_orders, 0) >= 4 THEN 'high_value'
        WHEN COALESCE(s.completed_orders, 0) >= 2 THEN 'repeat'
        WHEN COALESCE(s.completed_orders, 0) = 1 THEN 'one_time'
        ELSE 'no_purchase'
    END AS customer_segment
FROM stg_customers c
LEFT JOIN first_order f
    ON c.customer_id = f.customer_id
LEFT JOIN customer_order_summary s
    ON c.customer_id = s.customer_id;

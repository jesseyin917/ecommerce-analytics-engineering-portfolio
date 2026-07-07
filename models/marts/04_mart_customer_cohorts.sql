DROP TABLE IF EXISTS mart_customer_cohorts;

CREATE TABLE mart_customer_cohorts AS
WITH cohort_orders AS (
    SELECT
        c.customer_id,
        STRFTIME('%Y-%m-01', c.first_order_date) AS cohort_month,
        STRFTIME('%Y-%m-01', o.order_date) AS activity_month,
        (CAST(STRFTIME('%Y', o.order_date) AS INTEGER) - CAST(STRFTIME('%Y', c.first_order_date) AS INTEGER)) * 12
            + (CAST(STRFTIME('%m', o.order_date) AS INTEGER) - CAST(STRFTIME('%m', c.first_order_date) AS INTEGER)) AS months_since_first_order,
        o.net_revenue
    FROM dim_customers c
    INNER JOIN fct_orders o
        ON c.customer_id = o.customer_id
    WHERE c.first_order_date IS NOT NULL
        AND o.status = 'completed'
)
SELECT
    cohort_month,
    activity_month,
    months_since_first_order,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(net_revenue), 2) AS cohort_revenue
FROM cohort_orders
GROUP BY cohort_month, activity_month, months_since_first_order
ORDER BY cohort_month, months_since_first_order;

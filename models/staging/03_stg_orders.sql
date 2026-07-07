DROP VIEW IF EXISTS stg_orders;

CREATE VIEW stg_orders AS
SELECT
    order_id,
    customer_id,
    DATE(order_date) AS order_date,
    LOWER(status) AS status,
    LOWER(payment_method) AS payment_method,
    LOWER(marketing_channel) AS marketing_channel
FROM raw_orders
WHERE order_id IS NOT NULL;

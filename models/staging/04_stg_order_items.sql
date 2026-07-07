DROP VIEW IF EXISTS stg_order_items;

CREATE VIEW stg_order_items AS
SELECT
    order_item_id,
    order_id,
    product_id,
    CAST(quantity AS INTEGER) AS quantity,
    CAST(unit_price AS REAL) AS unit_price,
    CAST(discount_rate AS REAL) AS discount_rate,
    CAST(quantity AS INTEGER) * CAST(unit_price AS REAL) * (1 - CAST(discount_rate AS REAL)) AS gross_item_revenue
FROM raw_order_items
WHERE order_item_id IS NOT NULL;

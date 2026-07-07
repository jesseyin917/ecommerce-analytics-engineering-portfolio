DROP VIEW IF EXISTS stg_products;

CREATE VIEW stg_products AS
SELECT
    product_id,
    product_name,
    category,
    CAST(unit_price AS REAL) AS unit_price,
    CAST(unit_cost AS REAL) AS unit_cost
FROM raw_products
WHERE product_id IS NOT NULL;

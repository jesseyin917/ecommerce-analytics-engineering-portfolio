DROP VIEW IF EXISTS stg_customers;

CREATE VIEW stg_customers AS
SELECT
    customer_id,
    DATE(signup_date) AS signup_date,
    acquisition_channel,
    region,
    age_band
FROM raw_customers
WHERE customer_id IS NOT NULL;

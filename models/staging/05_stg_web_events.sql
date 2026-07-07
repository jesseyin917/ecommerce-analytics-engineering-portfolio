DROP VIEW IF EXISTS stg_web_events;

CREATE VIEW stg_web_events AS
SELECT
    event_id,
    customer_id,
    DATE(event_date) AS event_date,
    LOWER(channel) AS channel,
    LOWER(event_type) AS event_type
FROM raw_web_events
WHERE event_id IS NOT NULL;

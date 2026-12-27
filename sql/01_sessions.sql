-- Flattens a GA4-style export (nested event_params) into one row per session.
CREATE OR REPLACE TABLE sessions AS
WITH flat AS (
    SELECT user_pseudo_id, event_name, to_timestamp(event_timestamp / 1000000) AS ts, device, source,
           (SELECT p.int_value FROM (SELECT UNNEST(event_params) AS p) WHERE p.key = 'ga_session_id') AS session_id,
           (SELECT p.string_value FROM (SELECT UNNEST(event_params) AS p) WHERE p.key = 'page_location') AS page
    FROM events
)
SELECT user_pseudo_id || '-' || session_id AS session_key, user_pseudo_id,
       MIN(ts) AS started_at, ANY_VALUE(device) AS device, ARG_MIN(source, ts) AS source, ARG_MIN(page, ts) AS landing_page,
       COUNT(*) FILTER (WHERE event_name = 'page_view') AS page_views,
       MIN(ts) FILTER (WHERE event_name = 'view_item') AS viewed_at,
       MIN(ts) FILTER (WHERE event_name = 'add_to_cart') AS carted_at,
       MIN(ts) FILTER (WHERE event_name = 'begin_checkout') AS checkout_at,
       MIN(ts) FILTER (WHERE event_name = 'purchase') AS purchased_at
FROM flat WHERE session_id IS NOT NULL GROUP BY user_pseudo_id, session_id;

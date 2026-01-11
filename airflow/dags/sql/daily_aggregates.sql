-- Airflow will substitute {{ ds }} = execution date (YYYY-MM-DD)
-- We treat {{ ds }} as "day to compute".

-- 1) daily_event_counts
INSERT INTO analytics.daily_event_counts (day, event_type, event_count)
SELECT
  DATE('{{ ds }}') AS day,
  event_type,
  COUNT(*)::bigint AS event_count
FROM public.raw_events
WHERE ts >= DATE('{{ ds }}')
  AND ts <  DATE('{{ ds }}') + INTERVAL '1 day'
GROUP BY event_type
ON CONFLICT (day, event_type)
DO UPDATE SET event_count = EXCLUDED.event_count;

-- 2) daily_active_users (DAU)
INSERT INTO analytics.daily_active_users (day, dau)
SELECT
  DATE('{{ ds }}') AS day,
  COUNT(DISTINCT user_id)::bigint AS dau
FROM public.raw_events
WHERE ts >= DATE('{{ ds }}')
  AND ts <  DATE('{{ ds }}') + INTERVAL '1 day'
ON CONFLICT (day)
DO UPDATE SET dau = EXCLUDED.dau;

-- 3) daily_funnel (unique users at steps)
WITH day_events AS (
  SELECT user_id, event_type
  FROM public.raw_events
  WHERE ts >= DATE('{{ ds }}')
    AND ts <  DATE('{{ ds }}') + INTERVAL '1 day'
),
counts AS (
  SELECT
    COUNT(DISTINCT CASE WHEN event_type='add_to_cart' THEN user_id END)::bigint AS add_to_cart_users,
    COUNT(DISTINCT CASE WHEN event_type='checkout_started' THEN user_id END)::bigint AS checkout_started_users,
    COUNT(DISTINCT CASE WHEN event_type='payment_success' THEN user_id END)::bigint AS payment_success_users,
    COUNT(DISTINCT CASE WHEN event_type='payment_failed' THEN user_id END)::bigint AS payment_failed_users
  FROM day_events
)
INSERT INTO analytics.daily_funnel (
  day,
  add_to_cart_users,
  checkout_started_users,
  payment_success_users,
  payment_failed_users,
  cart_to_checkout_rate,
  checkout_to_success_rate
)
SELECT
  DATE('{{ ds }}') AS day,
  add_to_cart_users,
  checkout_started_users,
  payment_success_users,
  payment_failed_users,
  CASE WHEN add_to_cart_users = 0 THEN 0
       ELSE checkout_started_users::double precision / add_to_cart_users END AS cart_to_checkout_rate,
  CASE WHEN checkout_started_users = 0 THEN 0
       ELSE payment_success_users::double precision / checkout_started_users END AS checkout_to_success_rate
FROM counts
ON CONFLICT (day)
DO UPDATE SET
  add_to_cart_users = EXCLUDED.add_to_cart_users,
  checkout_started_users = EXCLUDED.checkout_started_users,
  payment_success_users = EXCLUDED.payment_success_users,
  payment_failed_users = EXCLUDED.payment_failed_users,
  cart_to_checkout_rate = EXCLUDED.cart_to_checkout_rate,
  checkout_to_success_rate = EXCLUDED.checkout_to_success_rate;

-- 4) daily_revenue (sum metadata.amount for payment_success)
INSERT INTO analytics.daily_revenue (day, payment_success_count, payment_failed_count, revenue)
SELECT
  DATE('{{ ds }}') AS day,
  COUNT(*) FILTER (WHERE event_type='payment_success')::bigint AS payment_success_count,
  COUNT(*) FILTER (WHERE event_type='payment_failed')::bigint AS payment_failed_count,
  COALESCE(SUM(
    CASE WHEN event_type='payment_success'
         THEN (metadata->>'amount')::numeric
         ELSE 0 END
  ),0)::numeric(18,2) AS revenue
FROM public.raw_events
WHERE ts >= DATE('{{ ds }}')
  AND ts <  DATE('{{ ds }}') + INTERVAL '1 day'
ON CONFLICT (day)
DO UPDATE SET
  payment_success_count = EXCLUDED.payment_success_count,
  payment_failed_count = EXCLUDED.payment_failed_count,
  revenue = EXCLUDED.revenue;

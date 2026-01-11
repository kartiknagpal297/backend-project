CREATE SCHEMA IF NOT EXISTS analytics;

-- 1) Daily event counts
CREATE TABLE IF NOT EXISTS analytics.daily_event_counts (
  day date NOT NULL,
  event_type text NOT NULL,
  event_count bigint NOT NULL,
  PRIMARY KEY (day, event_type)
);

-- 2) Daily active users (DAU)
CREATE TABLE IF NOT EXISTS analytics.daily_active_users (
  day date PRIMARY KEY,
  dau bigint NOT NULL
);

-- 3) Daily funnel (users at each step)
CREATE TABLE IF NOT EXISTS analytics.daily_funnel (
  day date PRIMARY KEY,
  add_to_cart_users bigint NOT NULL,
  checkout_started_users bigint NOT NULL,
  payment_success_users bigint NOT NULL,
  payment_failed_users bigint NOT NULL,
  cart_to_checkout_rate double precision NOT NULL,
  checkout_to_success_rate double precision NOT NULL
);

-- 4) Daily revenue (simple v1: sum amount for payment_success)
CREATE TABLE IF NOT EXISTS analytics.daily_revenue (
  day date PRIMARY KEY,
  payment_success_count bigint NOT NULL,
  payment_failed_count bigint NOT NULL,
  revenue numeric(18,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS raw_events (
  event_id UUID PRIMARY KEY,
  event_type TEXT NOT NULL,
  user_id TEXT NOT NULL,
  ts TIMESTAMPTZ NOT NULL,
  source TEXT NOT NULL,
  client_id TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  received_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_raw_events_ts ON raw_events (ts);
CREATE INDEX IF NOT EXISTS idx_raw_events_type_ts ON raw_events (event_type, ts);
CREATE INDEX IF NOT EXISTS idx_raw_events_user_ts ON raw_events (user_id, ts);
CREATE INDEX IF NOT EXISTS idx_raw_events_client_ts ON raw_events (client_id, ts);

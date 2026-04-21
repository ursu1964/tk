-- 003_analytics.sql
-- Analytics, forecasting, and reporting tables.

CREATE TABLE metric_definition (
  metric_definition_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text NOT NULL UNIQUE,
  name text NOT NULL,
  description text,
  unit text,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE metric_fact (
  metric_fact_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  metric_definition_id uuid NOT NULL REFERENCES metric_definition(metric_definition_id),
  metric_granularity_id smallint REFERENCES metric_granularity_lu(metric_granularity_id),
  bucket_start_at timestamptz NOT NULL,
  bucket_end_at timestamptz NOT NULL,
  value_numeric numeric,
  value_text text,
  source_system_id uuid REFERENCES source_system(source_system_id),
  incident_id uuid REFERENCES incident(incident_id),
  server_id uuid REFERENCES server(server_id),
  application_id uuid REFERENCES application(application_id),
  event_id uuid REFERENCES event(event_id),
  alert_id uuid REFERENCES alert(alert_id),
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (bucket_end_at > bucket_start_at),
  CHECK (num_nonnulls(incident_id, server_id, application_id, event_id, alert_id) = 1),
  CHECK (num_nonnulls(value_numeric, value_text) = 1)
);

CREATE TABLE incident_daily_snapshot (
  snapshot_date date NOT NULL,
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  state_id smallint REFERENCES incident_state_lu(incident_state_id),
  priority_id smallint REFERENCES incident_priority_lu(incident_priority_id),
  severity_id smallint REFERENCES incident_severity_lu(incident_severity_id),
  opened_at timestamptz,
  resolved_at timestamptz,
  closed_at timestamptz,
  age_hours numeric,
  is_open boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (snapshot_date, incident_id)
);

CREATE TABLE event_hourly_rollup (
  event_hourly_rollup_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  bucket_hour timestamptz NOT NULL,
  event_type_id smallint NOT NULL REFERENCES event_type_lu(event_type_id),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  server_id uuid REFERENCES server(server_id),
  application_id uuid REFERENCES application(application_id),
  event_count integer NOT NULL DEFAULT 0,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (event_count >= 0)
);

CREATE UNIQUE INDEX ux_event_hourly_rollup_bucket_dims
  ON event_hourly_rollup (
    bucket_hour,
    event_type_id,
    source_system_id,
    COALESCE(server_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(application_id, '00000000-0000-0000-0000-000000000000'::uuid)
  );

CREATE TABLE forecast_run (
  forecast_run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  metric_definition_id uuid REFERENCES metric_definition(metric_definition_id),
  model_name text NOT NULL,
  model_version text,
  horizon integer NOT NULL,
  started_at timestamptz NOT NULL DEFAULT now(),
  finished_at timestamptz,
  status text NOT NULL,
  parameters jsonb,
  CHECK (horizon > 0)
);

CREATE TABLE forecast_result (
  forecast_result_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  forecast_run_id uuid NOT NULL REFERENCES forecast_run(forecast_run_id) ON DELETE CASCADE,
  bucket_start_at timestamptz NOT NULL,
  bucket_end_at timestamptz NOT NULL,
  predicted_value numeric NOT NULL,
  lower_bound numeric,
  upper_bound numeric,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (bucket_end_at > bucket_start_at)
);

CREATE TABLE report_definition (
  report_definition_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text NOT NULL UNIQUE,
  name text NOT NULL,
  description text,
  definition jsonb NOT NULL,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE report_execution (
  report_execution_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  report_definition_id uuid NOT NULL REFERENCES report_definition(report_definition_id) ON DELETE CASCADE,
  executed_at timestamptz NOT NULL DEFAULT now(),
  status text NOT NULL,
  parameters jsonb,
  result_payload jsonb,
  row_count integer NOT NULL DEFAULT 0,
  CHECK (row_count >= 0)
);

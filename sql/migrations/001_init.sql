-- 001_init.sql
-- Core extension, lookup tables, and primary entities.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE source_system (
  source_system_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code text NOT NULL UNIQUE,
  name text NOT NULL,
  description text,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE incident_state_lu (
  incident_state_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE incident_priority_lu (
  incident_priority_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE incident_severity_lu (
  incident_severity_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE incident_urgency_lu (
  incident_urgency_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE incident_impact_lu (
  incident_impact_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE event_type_lu (
  event_type_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE alert_status_lu (
  alert_status_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE correlation_rule_type_lu (
  correlation_rule_type_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE relation_type_lu (
  relation_type_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE link_type_lu (
  link_type_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE metric_granularity_lu (
  metric_granularity_id smallserial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  name text NOT NULL
);

CREATE TABLE team (
  team_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  code text NOT NULL,
  name text NOT NULL,
  description text,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id),
  UNIQUE (source_system_id, code)
);

CREATE TABLE person (
  person_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  display_name text NOT NULL,
  email text,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id),
  UNIQUE (source_system_id, email)
);

CREATE TABLE incident (
  incident_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  incident_number text NOT NULL,
  state_id smallint NOT NULL REFERENCES incident_state_lu(incident_state_id),
  priority_id smallint REFERENCES incident_priority_lu(incident_priority_id),
  severity_id smallint REFERENCES incident_severity_lu(incident_severity_id),
  urgency_id smallint REFERENCES incident_urgency_lu(incident_urgency_id),
  impact_id smallint REFERENCES incident_impact_lu(incident_impact_id),
  short_description text NOT NULL,
  description text,
  category text,
  subcategory text,
  assignment_group_id uuid REFERENCES team(team_id),
  assigned_to_person_id uuid REFERENCES person(person_id),
  opened_at timestamptz NOT NULL,
  resolved_at timestamptz,
  closed_at timestamptz,
  updated_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (resolved_at IS NULL OR resolved_at >= opened_at),
  CHECK (closed_at IS NULL OR closed_at >= opened_at),
  UNIQUE (source_system_id, source_record_id),
  UNIQUE (source_system_id, incident_number)
);

CREATE TABLE server (
  server_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  hostname text NOT NULL,
  fqdn text,
  environment text,
  ip_address inet,
  os_name text,
  os_version text,
  lifecycle_status text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id),
  UNIQUE (source_system_id, hostname)
);

CREATE TABLE application (
  application_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  name text NOT NULL,
  business_service text,
  owner_team_id uuid REFERENCES team(team_id),
  criticality text,
  lifecycle_status text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id),
  UNIQUE (source_system_id, name)
);

CREATE TABLE event (
  event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  event_type_id smallint REFERENCES event_type_lu(event_type_id),
  occurred_at timestamptz NOT NULL,
  ingested_at timestamptz NOT NULL DEFAULT now(),
  source_host text,
  source_application text,
  severity text,
  fingerprint text,
  message text NOT NULL,
  raw_payload jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id)
);

CREATE TABLE alert (
  alert_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid NOT NULL REFERENCES source_system(source_system_id),
  source_record_id text NOT NULL,
  alert_status_id smallint REFERENCES alert_status_lu(alert_status_id),
  generated_at timestamptz NOT NULL,
  title text NOT NULL,
  summary text,
  fingerprint text,
  dedup_key text,
  raw_payload jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (source_system_id, source_record_id)
);

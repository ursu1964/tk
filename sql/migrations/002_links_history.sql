-- 002_links_history.sql
-- Many-to-many link tables, correlation model, and history tracking.

CREATE TABLE application_server_link (
  application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  server_id uuid NOT NULL REFERENCES server(server_id) ON DELETE CASCADE,
  relation_type_id smallint NOT NULL REFERENCES relation_type_lu(relation_type_id),
  valid_from timestamptz NOT NULL DEFAULT now(),
  valid_to timestamptz,
  PRIMARY KEY (application_id, server_id, valid_from),
  CHECK (valid_to IS NULL OR valid_to > valid_from),
  EXCLUDE USING gist (
    application_id WITH =,
    server_id WITH =,
    tstzrange(valid_from, COALESCE(valid_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE application_dependency_link (
  application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  depends_on_application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  relation_type_id smallint NOT NULL REFERENCES relation_type_lu(relation_type_id),
  valid_from timestamptz NOT NULL DEFAULT now(),
  valid_to timestamptz,
  PRIMARY KEY (application_id, depends_on_application_id, valid_from),
  CHECK (application_id <> depends_on_application_id),
  CHECK (valid_to IS NULL OR valid_to > valid_from),
  EXCLUDE USING gist (
    application_id WITH =,
    depends_on_application_id WITH =,
    tstzrange(valid_from, COALESCE(valid_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE incident_server_link (
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  server_id uuid NOT NULL REFERENCES server(server_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  link_type_id smallint REFERENCES link_type_lu(link_type_id),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (incident_id, server_id)
);

CREATE TABLE incident_application_link (
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  link_type_id smallint REFERENCES link_type_lu(link_type_id),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (incident_id, application_id)
);

CREATE TABLE incident_event_link (
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  event_id uuid NOT NULL REFERENCES event(event_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  link_type_id smallint REFERENCES link_type_lu(link_type_id),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (incident_id, event_id)
);

CREATE TABLE incident_alert_link (
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  alert_id uuid NOT NULL REFERENCES alert(alert_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  link_type_id smallint REFERENCES link_type_lu(link_type_id),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (incident_id, alert_id)
);

CREATE TABLE event_server_link (
  event_id uuid NOT NULL REFERENCES event(event_id) ON DELETE CASCADE,
  server_id uuid NOT NULL REFERENCES server(server_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (event_id, server_id)
);

CREATE TABLE event_application_link (
  event_id uuid NOT NULL REFERENCES event(event_id) ON DELETE CASCADE,
  application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (event_id, application_id)
);

CREATE TABLE event_alert_link (
  event_id uuid NOT NULL REFERENCES event(event_id) ON DELETE CASCADE,
  alert_id uuid NOT NULL REFERENCES alert(alert_id) ON DELETE CASCADE,
  linked_at timestamptz NOT NULL DEFAULT now(),
  confidence_score numeric(5,4),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
  PRIMARY KEY (event_id, alert_id)
);

CREATE TABLE correlation_rule (
  correlation_rule_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid REFERENCES source_system(source_system_id),
  correlation_rule_type_id smallint REFERENCES correlation_rule_type_lu(correlation_rule_type_id),
  name text NOT NULL,
  description text,
  is_enabled boolean NOT NULL DEFAULT true,
  version integer NOT NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE correlation_rule_condition (
  correlation_rule_condition_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  correlation_rule_id uuid NOT NULL REFERENCES correlation_rule(correlation_rule_id) ON DELETE CASCADE,
  sequence_no integer NOT NULL,
  logical_group text,
  field_name text NOT NULL,
  operator text NOT NULL,
  comparison_value text,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (sequence_no > 0),
  UNIQUE (correlation_rule_id, sequence_no)
);

CREATE TABLE correlation_run (
  correlation_run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  correlation_rule_id uuid REFERENCES correlation_rule(correlation_rule_id),
  started_at timestamptz NOT NULL DEFAULT now(),
  finished_at timestamptz,
  status text NOT NULL,
  input_window_start timestamptz,
  input_window_end timestamptz,
  match_count integer NOT NULL DEFAULT 0
);

CREATE TABLE correlation_group (
  correlation_group_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  correlation_rule_id uuid REFERENCES correlation_rule(correlation_rule_id),
  created_at timestamptz NOT NULL DEFAULT now(),
  closed_at timestamptz,
  confidence_score numeric(5,4),
  status text NOT NULL
);

CREATE TABLE correlation_group_member (
  correlation_group_id uuid NOT NULL REFERENCES correlation_group(correlation_group_id) ON DELETE CASCADE,
  member_type text NOT NULL,
  member_id uuid NOT NULL,
  matched_at timestamptz NOT NULL DEFAULT now(),
  confidence_score numeric(5,4),
  PRIMARY KEY (correlation_group_id, member_type, member_id),
  CHECK (member_type IN ('incident', 'event', 'alert', 'server', 'application')),
  CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1))
);

CREATE TABLE correlation_match (
  correlation_match_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  correlation_run_id uuid NOT NULL REFERENCES correlation_run(correlation_run_id) ON DELETE CASCADE,
  correlation_rule_id uuid REFERENCES correlation_rule(correlation_rule_id),
  subject_type text NOT NULL,
  subject_id uuid NOT NULL,
  target_type text NOT NULL,
  target_id uuid NOT NULL,
  score numeric(5,4),
  matched_at timestamptz NOT NULL DEFAULT now(),
  CHECK (subject_type IN ('incident', 'event', 'alert', 'server', 'application')),
  CHECK (target_type IN ('incident', 'event', 'alert', 'server', 'application')),
  CHECK (score IS NULL OR (score >= 0 AND score <= 1))
);

CREATE TABLE incident_version (
  incident_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id uuid NOT NULL REFERENCES incident(incident_id) ON DELETE CASCADE,
  version_no integer NOT NULL,
  effective_from timestamptz NOT NULL,
  effective_to timestamptz,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  state_id smallint REFERENCES incident_state_lu(incident_state_id),
  priority_id smallint REFERENCES incident_priority_lu(incident_priority_id),
  severity_id smallint REFERENCES incident_severity_lu(incident_severity_id),
  urgency_id smallint REFERENCES incident_urgency_lu(incident_urgency_id),
  impact_id smallint REFERENCES incident_impact_lu(incident_impact_id),
  short_description text,
  description text,
  category text,
  subcategory text,
  assignment_group_id uuid REFERENCES team(team_id),
  assigned_to_person_id uuid REFERENCES person(person_id),
  opened_at timestamptz,
  resolved_at timestamptz,
  closed_at timestamptz,
  CHECK (version_no > 0),
  UNIQUE (incident_id, version_no),
  CHECK (effective_to IS NULL OR effective_to > effective_from),
  EXCLUDE USING gist (
    incident_id WITH =,
    tstzrange(effective_from, COALESCE(effective_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE server_version (
  server_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  server_id uuid NOT NULL REFERENCES server(server_id) ON DELETE CASCADE,
  version_no integer NOT NULL,
  effective_from timestamptz NOT NULL,
  effective_to timestamptz,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  hostname text,
  fqdn text,
  environment text,
  ip_address inet,
  os_name text,
  os_version text,
  lifecycle_status text,
  CHECK (version_no > 0),
  UNIQUE (server_id, version_no),
  CHECK (effective_to IS NULL OR effective_to > effective_from),
  EXCLUDE USING gist (
    server_id WITH =,
    tstzrange(effective_from, COALESCE(effective_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE application_version (
  application_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  application_id uuid NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  version_no integer NOT NULL,
  effective_from timestamptz NOT NULL,
  effective_to timestamptz,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  name text,
  business_service text,
  owner_team_id uuid REFERENCES team(team_id),
  criticality text,
  lifecycle_status text,
  CHECK (version_no > 0),
  UNIQUE (application_id, version_no),
  CHECK (effective_to IS NULL OR effective_to > effective_from),
  EXCLUDE USING gist (
    application_id WITH =,
    tstzrange(effective_from, COALESCE(effective_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE event_version (
  event_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  event_id uuid NOT NULL REFERENCES event(event_id) ON DELETE CASCADE,
  version_no integer NOT NULL,
  effective_from timestamptz NOT NULL,
  effective_to timestamptz,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  event_type_id smallint REFERENCES event_type_lu(event_type_id),
  occurred_at timestamptz,
  source_host text,
  source_application text,
  severity text,
  fingerprint text,
  message text,
  raw_payload jsonb,
  CHECK (version_no > 0),
  UNIQUE (event_id, version_no),
  CHECK (effective_to IS NULL OR effective_to > effective_from),
  EXCLUDE USING gist (
    event_id WITH =,
    tstzrange(effective_from, COALESCE(effective_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE alert_version (
  alert_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  alert_id uuid NOT NULL REFERENCES alert(alert_id) ON DELETE CASCADE,
  version_no integer NOT NULL,
  effective_from timestamptz NOT NULL,
  effective_to timestamptz,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  alert_status_id smallint REFERENCES alert_status_lu(alert_status_id),
  generated_at timestamptz,
  title text,
  summary text,
  fingerprint text,
  dedup_key text,
  raw_payload jsonb,
  CHECK (version_no > 0),
  UNIQUE (alert_id, version_no),
  CHECK (effective_to IS NULL OR effective_to > effective_from),
  EXCLUDE USING gist (
    alert_id WITH =,
    tstzrange(effective_from, COALESCE(effective_to, 'infinity'::timestamptz), '[)') WITH &&
  )
);

CREATE TABLE audit_log (
  audit_log_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system_id uuid REFERENCES source_system(source_system_id),
  entity_type text NOT NULL,
  entity_id uuid NOT NULL,
  action text NOT NULL,
  changed_by text,
  changed_at timestamptz NOT NULL DEFAULT now(),
  before_data jsonb,
  after_data jsonb
);

-- 004_indexes.sql
-- Supporting indexes for performance and common query paths.

CREATE INDEX idx_incident_state_opened_at ON incident (state_id, opened_at DESC);
CREATE INDEX idx_incident_priority_opened_at ON incident (priority_id, opened_at DESC);
CREATE INDEX idx_incident_opened_at ON incident (opened_at DESC);
CREATE INDEX idx_incident_resolved_at ON incident (resolved_at DESC);
CREATE INDEX idx_incident_open_only ON incident (opened_at DESC) WHERE resolved_at IS NULL;
CREATE INDEX idx_incident_updated_at ON incident (updated_at DESC);

CREATE INDEX idx_server_hostname ON server (hostname);
CREATE INDEX idx_server_environment ON server (environment);
CREATE INDEX idx_server_updated_at ON server (updated_at DESC);
CREATE INDEX idx_server_source_updated_at ON server (source_system_id, updated_at DESC);

CREATE INDEX idx_application_name ON application (name);
CREATE INDEX idx_application_owner_team ON application (owner_team_id);
CREATE INDEX idx_application_updated_at ON application (updated_at DESC);
CREATE INDEX idx_application_source_updated_at ON application (source_system_id, updated_at DESC);
CREATE INDEX idx_incident_assignment_group_id ON incident (assignment_group_id);
CREATE INDEX idx_incident_assigned_to_person_id ON incident (assigned_to_person_id);
CREATE INDEX idx_application_version_owner_team_id ON application_version (owner_team_id);

CREATE INDEX idx_event_occurred_at ON event (occurred_at DESC);
CREATE INDEX idx_event_ingested_at ON event (ingested_at DESC);
CREATE INDEX idx_event_fingerprint ON event (fingerprint);
CREATE INDEX idx_event_type_occurred_at ON event (event_type_id, occurred_at DESC);
CREATE INDEX idx_event_source_occurred_at ON event (source_system_id, occurred_at DESC);

CREATE INDEX idx_alert_generated_at ON alert (generated_at DESC);
CREATE INDEX idx_alert_fingerprint ON alert (fingerprint);
CREATE INDEX idx_alert_status_generated_at ON alert (alert_status_id, generated_at DESC);
CREATE INDEX idx_alert_source_generated_at ON alert (source_system_id, generated_at DESC);

CREATE INDEX idx_app_server_server_id ON application_server_link (server_id);
CREATE INDEX idx_app_server_application_id ON application_server_link (application_id);
CREATE INDEX idx_app_depends_on ON application_dependency_link (depends_on_application_id);
CREATE INDEX idx_app_depends_on_application_id ON application_dependency_link (application_id);
CREATE INDEX idx_incident_server_server_id ON incident_server_link (server_id);
CREATE INDEX idx_incident_application_application_id ON incident_application_link (application_id);
CREATE INDEX idx_incident_event_event_id ON incident_event_link (event_id);
CREATE INDEX idx_incident_alert_alert_id ON incident_alert_link (alert_id);
CREATE INDEX idx_event_server_server_id ON event_server_link (server_id);
CREATE INDEX idx_event_application_application_id ON event_application_link (application_id);
CREATE INDEX idx_event_alert_alert_id ON event_alert_link (alert_id);

CREATE INDEX idx_corr_rule_enabled ON correlation_rule (is_enabled, updated_at DESC);
CREATE INDEX idx_corr_rule_condition_rule_id ON correlation_rule_condition (correlation_rule_id, sequence_no);
CREATE INDEX idx_corr_run_started_at ON correlation_run (started_at DESC);
CREATE INDEX idx_corr_group_created_at ON correlation_group (created_at DESC);
CREATE INDEX idx_corr_match_run_id ON correlation_match (correlation_run_id);
CREATE INDEX idx_corr_match_subject ON correlation_match (subject_type, subject_id);
CREATE INDEX idx_corr_match_target ON correlation_match (target_type, target_id);

CREATE INDEX idx_incident_version_incident_id_version_no ON incident_version (incident_id, version_no DESC);
CREATE INDEX idx_incident_version_current ON incident_version (incident_id) WHERE effective_to IS NULL;
CREATE INDEX idx_incident_version_assignment_group_id ON incident_version (assignment_group_id);
CREATE INDEX idx_incident_version_assigned_to_person_id ON incident_version (assigned_to_person_id);
CREATE INDEX idx_server_version_server_id_version_no ON server_version (server_id, version_no DESC);
CREATE INDEX idx_server_version_current ON server_version (server_id) WHERE effective_to IS NULL;
CREATE INDEX idx_application_version_application_id_version_no ON application_version (application_id, version_no DESC);
CREATE INDEX idx_application_version_current ON application_version (application_id) WHERE effective_to IS NULL;
CREATE INDEX idx_event_version_event_id_version_no ON event_version (event_id, version_no DESC);
CREATE INDEX idx_event_version_current ON event_version (event_id) WHERE effective_to IS NULL;
CREATE INDEX idx_alert_version_alert_id_version_no ON alert_version (alert_id, version_no DESC);
CREATE INDEX idx_alert_version_current ON alert_version (alert_id) WHERE effective_to IS NULL;
CREATE INDEX idx_audit_log_entity ON audit_log (entity_type, entity_id, changed_at DESC);
CREATE INDEX idx_audit_log_changed_at ON audit_log (changed_at DESC);

CREATE INDEX idx_metric_fact_metric_bucket ON metric_fact (metric_definition_id, bucket_start_at DESC);
CREATE INDEX idx_metric_fact_metric_source_bucket ON metric_fact (metric_definition_id, source_system_id, bucket_start_at DESC);
CREATE INDEX idx_metric_fact_incident ON metric_fact (incident_id);
CREATE INDEX idx_metric_fact_server ON metric_fact (server_id);
CREATE INDEX idx_metric_fact_application ON metric_fact (application_id);
CREATE INDEX idx_metric_fact_event ON metric_fact (event_id);
CREATE INDEX idx_metric_fact_alert ON metric_fact (alert_id);
CREATE INDEX idx_metric_fact_bucket_start_at ON metric_fact (bucket_start_at DESC);
CREATE INDEX idx_incident_daily_snapshot_incident ON incident_daily_snapshot (incident_id, snapshot_date DESC);
CREATE INDEX idx_incident_daily_snapshot_date ON incident_daily_snapshot (snapshot_date DESC);
CREATE INDEX idx_event_hourly_rollup_hour ON event_hourly_rollup (bucket_hour DESC);
CREATE INDEX idx_forecast_run_started_at ON forecast_run (started_at DESC);
CREATE INDEX idx_forecast_result_run_id ON forecast_result (forecast_run_id, bucket_start_at);
CREATE INDEX idx_forecast_result_bucket_start_at ON forecast_result (bucket_start_at DESC);
CREATE INDEX idx_report_execution_report_id ON report_execution (report_definition_id, executed_at DESC);
CREATE INDEX idx_report_execution_executed_at ON report_execution (executed_at DESC);

CREATE INDEX idx_event_occurred_at_brin ON event USING brin (occurred_at);
CREATE INDEX idx_metric_fact_bucket_start_at_brin ON metric_fact USING brin (bucket_start_at);
CREATE INDEX idx_audit_log_changed_at_brin ON audit_log USING brin (changed_at);

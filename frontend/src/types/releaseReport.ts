export type ReleaseReportArtifact = {
  generated_at: string;
  metadata: {
    date?: string | null;
    reviewer?: string | null;
    environment?: string | null;
    namespace?: string | null;
    image_tag?: string | null;
    deploy_workflow_run?: string | null;
    verify_workflow_run?: string | null;
    rollback_workflow_run?: string | null;
  };
  deploy?: Record<string, unknown>;
  smoke?: {
    verdict?: {
      release_gate_decision?: string | null;
      reason?: string | null;
    } | null;
    checks?: Array<Record<string, unknown>>;
    [key: string]: unknown;
  };
  verify?: Record<string, unknown>;
  approval?: Record<string, unknown>;
  rollback?: {
    rollback_status?: string | null;
    artifact_path?: string | null;
    [key: string]: unknown;
  };
  shadow?: {
    window_complete?: boolean | string | null;
    decision_accuracy?: number | null;
    override_rate?: number | null;
    rollback_rate?: number | null;
    canary_rejection_rate?: number | null;
    [key: string]: unknown;
  };
  security_notes?: string | null;
  reports_ui_url?: string | null;
  final_decision?: string | null;
};

export type ReleaseReportValidation = {
  complete: boolean;
  verdict_ok: boolean;
  missing: string[];
  warnings: string[];
  report: ReleaseReportArtifact | null;
};

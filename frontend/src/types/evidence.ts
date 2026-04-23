export type EvidenceArtifact = {
  name: string;
  path: string | null;
  present: boolean;
  required: boolean;
  status: string;
};

export type ReleaseEvidenceIndexRequest = {
  artifacts: Record<string, string | null>;
  report: Record<string, unknown>;
  markdown?: string | null;
  require_allow?: boolean;
};

export type ReleaseEvidenceIndexResponse = {
  complete: boolean;
  verdict_ok: boolean;
  missing: string[];
  warnings: string[];
  artifacts: EvidenceArtifact[];
  sections: string[];
  summary: string;
};

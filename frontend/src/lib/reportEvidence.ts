import type { ReleaseReportArtifact, ReleaseReportValidation } from "../types/releaseReport";
import type { DeploymentReadiness, DeploymentRehearsal, LiveRolloutProof, ObservabilityVerification, ProductionVerification, PromotionGate, RolloutRehearsal, RuntimeHealth, SelfHealingReport } from "../types/report";

function present(value: unknown): boolean {
  if (value == null) return false;
  if (typeof value === "string") return value.trim().length > 0 && value.trim().toLowerCase() !== "n/a";
  if (Array.isArray(value)) return value.length > 0;
  if (typeof value === "object") return Object.keys(value as Record<string, unknown>).length > 0;
  return true;
}

function getPath(value: unknown, path: string[]): unknown {
  return path.reduce<unknown>((current, key) => {
    if (!current || typeof current !== "object") {
      return undefined;
    }
    return (current as Record<string, unknown>)[key];
  }, value);
}

export type LiveReleaseEvidenceSnapshot = {
  environment?: string | null;
  namespace?: string | null;
  image_tag?: string | null;
  reports_ui_url?: string | null;
  deployment_readiness?: DeploymentReadiness | null;
  deployment_rehearsal?: DeploymentRehearsal | null;
  rollout_rehearsal?: RolloutRehearsal | null;
  live_rollout_proof?: LiveRolloutProof | null;
  observability_verification?: ObservabilityVerification | null;
  promotion_gate?: PromotionGate | null;
  production_verification?: ProductionVerification | null;
  runtime_health?: RuntimeHealth | null;
  self_healing?: SelfHealingReport | null;
  security_notes?: string | null;
  final_decision?: string | null;
};

export function buildLiveReleaseReportArtifact(snapshot: LiveReleaseEvidenceSnapshot): ReleaseReportArtifact {
  const smoke =
    snapshot.live_rollout_proof != null
      ? {
          verdict: {
            release_gate_decision: snapshot.live_rollout_proof.release_gate_decision ?? null,
            reason: snapshot.live_rollout_proof.rollback?.message ?? null,
          },
          checks: snapshot.live_rollout_proof.checks.map((check) => ({ check })),
        }
      : undefined;

  const approval = snapshot.promotion_gate
    ? {
        release_gate_decision: snapshot.promotion_gate.release_gate_decision,
      }
    : undefined;

  const rollback =
    snapshot.live_rollout_proof != null
      ? {
          rollback_status: snapshot.live_rollout_proof.rollback.status ?? null,
          artifact_path: "live-rollout-proof",
        }
      : undefined;

  const shadow = snapshot.promotion_gate?.shadow_status
    ? {
        window_complete: snapshot.promotion_gate.shadow_status.release_gate_ready,
      }
    : undefined;

  const verify =
    snapshot.runtime_health || snapshot.observability_verification || snapshot.production_verification || snapshot.promotion_gate
      ? {
          runtime_health: snapshot.runtime_health ?? null,
          observability_verification: snapshot.observability_verification ?? null,
          production_verification: snapshot.production_verification ?? null,
          promotion_gate: snapshot.promotion_gate ?? null,
        }
      : undefined;

  const deploy =
    snapshot.deployment_readiness || snapshot.deployment_rehearsal || snapshot.rollout_rehearsal
      ? {
          deployment_readiness: snapshot.deployment_readiness ?? null,
          deployment_rehearsal: snapshot.deployment_rehearsal ?? null,
          rollout_rehearsal: snapshot.rollout_rehearsal ?? null,
        }
      : undefined;

  return {
    generated_at: new Date().toISOString(),
    metadata: {
      environment: snapshot.environment ?? "n/a",
      namespace: snapshot.namespace ?? "n/a",
      image_tag: snapshot.image_tag ?? "n/a",
    },
    ...(deploy ? { deploy } : {}),
    ...(smoke ? { smoke } : {}),
    ...(verify ? { verify } : {}),
    ...(approval ? { approval } : {}),
    ...(rollback ? { rollback } : {}),
    ...(shadow ? { shadow } : {}),
    security_notes: snapshot.security_notes ?? null,
    reports_ui_url: snapshot.reports_ui_url ?? null,
    final_decision: snapshot.final_decision ?? snapshot.promotion_gate?.release_gate_decision ?? null,
  };
}

export function validateReleaseReportArtifact(report: ReleaseReportArtifact | null): ReleaseReportValidation {
  const missing: string[] = [];
  const warnings: string[] = [];

  if (!report) {
    return {
      complete: false,
      verdict_ok: false,
      missing: ["report"],
      warnings: ["release report is unavailable"],
      report: null,
    };
  }

  const smokeDecision = report.smoke?.verdict?.release_gate_decision ?? null;
  const finalDecision = report.final_decision ?? null;

  if (!present(report.metadata.environment)) missing.push("metadata.environment");
  if (!present(report.metadata.namespace)) missing.push("metadata.namespace");
  if (!present(report.metadata.image_tag)) missing.push("metadata.image_tag");
  if (!present(report.deploy)) {
    missing.push("deploy");
  } else {
    if (!present(getPath(report.deploy, ["deployment_readiness"]))) missing.push("deploy.deployment_readiness");
    if (!present(getPath(report.deploy, ["deployment_rehearsal"]))) missing.push("deploy.deployment_rehearsal");
    if (!present(getPath(report.deploy, ["rollout_rehearsal"]))) missing.push("deploy.rollout_rehearsal");
  }
  if (!present(report.smoke)) {
    missing.push("smoke");
  } else {
    if (!present(getPath(report.smoke, ["verdict"]))) missing.push("smoke.verdict");
    if (!present(getPath(report.smoke, ["checks"]))) missing.push("smoke.checks");
  }
  if (!present(report.verify)) {
    missing.push("verify");
  } else {
    if (!present(getPath(report.verify, ["runtime_health"]))) missing.push("verify.runtime_health");
    if (!present(getPath(report.verify, ["observability_verification"]))) missing.push("verify.observability_verification");
    if (!present(getPath(report.verify, ["production_verification"]))) missing.push("verify.production_verification");
    if (!present(getPath(report.verify, ["promotion_gate"]))) missing.push("verify.promotion_gate");
  }
  if (!present(report.approval)) {
    missing.push("approval");
  } else {
    if (!present(getPath(report.approval, ["release_gate_decision"]))) missing.push("approval.release_gate_decision");
  }
  if (!present(report.rollback)) {
    missing.push("rollback");
  } else {
    if (!present(getPath(report.rollback, ["rollback_status"]))) missing.push("rollback.rollback_status");
    if (!present(getPath(report.rollback, ["artifact_path"]))) missing.push("rollback.artifact_path");
  }
  if (!present(report.shadow)) {
    missing.push("shadow");
  } else {
    if (!present(getPath(report.shadow, ["window_complete"]))) missing.push("shadow.window_complete");
  }
  if (!present(report.security_notes)) warnings.push("security notes are missing");
  if (!present(report.reports_ui_url)) warnings.push("reports UI URL is missing");

  if (smokeDecision !== "ALLOW") {
    warnings.push(`smoke gate decision is ${smokeDecision ?? "n/a"}`);
  }
  if (finalDecision !== "ALLOW") {
    warnings.push(`final decision is ${finalDecision ?? "n/a"}`);
  }

  const complete = missing.length === 0;
  const verdict_ok = smokeDecision === "ALLOW" && finalDecision === "ALLOW";

  return {
    complete,
    verdict_ok,
    missing,
    warnings,
    report,
  };
}

export function parseReleaseReportMarkdown(markdown: string): ReleaseReportValidation {
  const sections = [
    "## 1. Deployment Verification",
    "## 2. Health Verification",
    "## 3. Observability Verification",
    "## 4. Promotion Gate Verification",
    "## 5. Release Verdict Consistency",
    "## 6. Rollback Verification",
    "## 7. Shadow-Mode Validation",
    "## 8. Security Verification",
    "## 9. Evidence Archive",
    "## 10. Final Decision",
  ];
  const missing = sections.filter((section) => !markdown.includes(section));
  const allow = /Decision:\s+ALLOW/.test(markdown) || /Final Decision[^]*ALLOW/.test(markdown);
  return {
    complete: missing.length === 0,
    verdict_ok: allow,
    missing,
    warnings: allow ? [] : ["release report markdown does not confirm ALLOW"],
    report: null,
  };
}

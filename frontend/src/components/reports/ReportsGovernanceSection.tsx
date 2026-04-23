import GovernanceStatusBanner from "./GovernanceStatusBanner";
import ReportQualityChecksCard from "./ReportQualityChecksCard";
import ReportDiagnosticsCard from "./ReportDiagnosticsCard";
import ApprovalWorkflowCard from "./ApprovalWorkflowCard";
import OverrideRequestsCard from "./OverrideRequestsCard";
import ReportAuditTrailCard from "./ReportAuditTrailCard";
import type { ReportControlPlane, ReportGovernance } from "../../types/report";

type Props = {
  governance: ReportGovernance | null;
  controlPlane: ReportControlPlane | null;
  activeSnapshotId: string | null;
  onLoadGovernance: () => void;
  onApprove: () => void;
  onReject: () => void;
};

export default function ReportsGovernanceSection({
  governance,
  controlPlane,
  activeSnapshotId,
  onLoadGovernance,
  onApprove,
  onReject,
}: Props) {
  return (
    <>
      <GovernanceStatusBanner data={governance} />

      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadGovernance}>
            Run Governance Checks
          </button>
          <div className="self-center text-sm text-gray-500">
            {activeSnapshotId ? `Snapshot ${activeSnapshotId}` : "No saved snapshot yet"}
          </div>
        </div>
      </section>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ReportQualityChecksCard items={governance?.quality_checks ?? []} />
        <ReportDiagnosticsCard data={governance?.diagnostics ?? null} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ApprovalWorkflowCard approval={governance?.approval} onApprove={onApprove} onReject={onReject} />
        <div className="space-y-6">
          <OverrideRequestsCard items={controlPlane?.overrides ?? []} />
          <ReportAuditTrailCard items={governance?.audit_trail ?? []} />
        </div>
      </div>

      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Audit Dashboard</h2>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="rounded-xl border p-4">
            <div className="text-xs uppercase text-gray-500">Audit trail</div>
            <div className="mt-1 text-lg font-semibold">{governance?.audit_trail.length ?? 0}</div>
            <div className="text-sm text-gray-600">Recorded governance events</div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-xs uppercase text-gray-500">Control overrides</div>
            <div className="mt-1 text-lg font-semibold">{controlPlane?.overrides.length ?? 0}</div>
            <div className="text-sm text-gray-600">Policy exceptions under control-plane review</div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-xs uppercase text-gray-500">Approval state</div>
            <div className="mt-1 text-lg font-semibold">{governance?.approval?.state ?? "N/A"}</div>
            <div className="text-sm text-gray-600">Latest governance decision</div>
          </div>
        </div>
      </section>
    </>
  );
}

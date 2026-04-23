import type { ReportApproval } from "../../types/report";

type Props = {
  approval?: ReportApproval | null;
  onApprove: () => void;
  onReject: () => void;
};

export default function ApprovalWorkflowCard({ approval, onApprove, onReject }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Approval Workflow</h2>

      <div className="mb-4 text-sm text-gray-600">
        Current state: {approval?.state ?? "N/A"}
      </div>
      <div className="mb-4 text-sm text-gray-600">
        Reviewer: {approval?.reviewer ?? "N/A"}
      </div>
      <div className="mb-4 text-sm text-gray-600">
        Reviewed at: {approval?.reviewed_at ? new Date(approval.reviewed_at).toLocaleString() : "N/A"}
      </div>

      <div className="flex gap-3">
        <button className="rounded-xl border px-4 py-2" onClick={onApprove}>
          Approve
        </button>
        <button className="rounded-xl border px-4 py-2" onClick={onReject}>
          Reject
        </button>
      </div>

      {approval?.review_note && (
        <div className="mt-4 rounded-xl border bg-gray-50 p-3 text-sm text-gray-700">
          {approval.review_note}
        </div>
      )}
    </section>
  );
}

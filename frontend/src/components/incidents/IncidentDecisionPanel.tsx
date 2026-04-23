import { useNavigate } from "react-router-dom";
import type { IncidentDecision } from "../../types/decision";

type Props = {
  incidentId: string;
  decision: IncidentDecision | null;
  loading?: boolean;
  error?: string | null;
};

export default function IncidentDecisionPanel({ incidentId, decision, loading = false, error = null }: Props) {
  const navigate = useNavigate();
  const recommendedAction = decision?.recommended_action ?? "Pending";
  const confidence = decision ? `${Math.round((decision.confidence ?? 0) * 100)}%` : "N/A";
  const policyDecision = decision?.policy?.decision ?? "pending";

  return (
    <div className="rounded-2xl border bg-white p-6">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold">Decision Panel</h3>
          <p className="text-sm text-gray-500">Incident-scoped recommendation, compliance state, and operator override path.</p>
        </div>
        <button
          type="button"
          onClick={() =>
            navigate(
              `/action-center?incidentId=${encodeURIComponent(incidentId)}${decision?.recommended_action ? `&action=${encodeURIComponent(decision.recommended_action)}` : ""}`,
            )
          }
          className="rounded-xl border border-gray-900 bg-gray-900 px-4 py-2 text-sm font-medium text-white"
        >
          Manual Override
        </button>
      </div>

      {loading ? (
        <div className="text-sm text-gray-500">Loading decision...</div>
      ) : error ? (
        <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900">{error}</div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          <div>
            <div className="text-xs uppercase text-gray-500">Recommended Action</div>
            <div className="font-medium">{recommendedAction}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Confidence</div>
            <div className="font-medium">{confidence}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Policy Decision</div>
            <div className="font-medium">{policyDecision}</div>
          </div>
          <div className="xl:col-span-3">
            <div className="text-xs uppercase text-gray-500">Reason</div>
            <div>{decision?.reason ?? "No decision recorded yet."}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Approval Required</div>
            <div>{decision?.approval_required ? "Yes" : "No"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Advisory Only</div>
            <div>{decision?.advisory_only ? "Yes" : "No"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Model</div>
            <div>{decision?.model ?? "n/a"}</div>
          </div>
          <div className="xl:col-span-3">
            <div className="text-xs uppercase text-gray-500">Alternatives</div>
            <div>{decision?.alternatives?.length ? decision.alternatives.join(", ") : "None"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Persisted Record</div>
            <div>{decision?.record ? `Yes · ${decision.record.created_at}` : "Preview only"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Audit Event</div>
            <div>{decision?.audit_event ? decision.audit_event.event_type : "Not yet recorded"}</div>
          </div>
        </div>
      )}
    </div>
  );
}


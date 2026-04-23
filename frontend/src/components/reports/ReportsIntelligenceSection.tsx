import MLInsightsCard from "./MLInsightsCard";
import MarlControlCard from "./MarlControlCard";
import MarlRecommendationPanel from "./MarlRecommendationPanel";
import AgentCoordinationCard from "./AgentCoordinationCard";
import AutonomyDashboardCard from "./AutonomyDashboardCard";
import AutonomyApprovalPanel from "./AutonomyApprovalPanel";
import AutonomyHistoryCard from "./AutonomyHistoryCard";
import AutonomyShadowStatusCard from "./AutonomyShadowStatusCard";
import ApprovalQueueCard from "./ApprovalQueueCard";
import ReplayHistoryCard from "./ReplayHistoryCard";
import type {
  AgentDashboard,
  AutonomyDashboard,
  AutonomyHistory,
  AutonomyMlDashboard,
  AutonomyMlHistory,
  AutonomyShadowStatus,
  MarlOverview,
  MarlRecommendation,
  MarlShadowComparison,
  MarlRunResult,
} from "../../types/report";

type Props = {
  mlDashboard: AutonomyMlDashboard | null;
  mlHistory: AutonomyMlHistory | null;
  mlError: string | null;
  onLoadMl: () => void;
  onRecomputeMl: () => void;
  marlOverview: MarlOverview | null;
  marlRunResult: MarlRunResult | null;
  marlRecommendations: MarlRecommendation[];
  marlShadowComparison: MarlShadowComparison | null;
  marlError: string | null;
  selectedMarlSnapshotId: string | null;
  selectedMarlCandidateKey: string | null;
  onSelectMarlSnapshot: (id: string) => void;
  onSelectMarlCandidate: (key: string) => void;
  onLoadMarl: () => void;
  onRunMarl: () => void;
  onApproveMarl: () => void;
  onRejectMarl: () => void;
  onTrainMarl: () => void;
  onRunMarlShadow: () => void;
  onPromoteMarl: (policyVersionId: string) => void;
  agentDashboard: AgentDashboard | null;
  agentError: string | null;
  onLoadAgents: () => void;
  onTriggerAgents: () => void;
  onPingAgents: () => void;
  autonomyDashboard: AutonomyDashboard | null;
  autonomyHistory: AutonomyHistory | null;
  autonomyShadowStatus: AutonomyShadowStatus | null;
  autonomyError: string | null;
  autonomyLiveEvent: string | null;
  autonomyLiveAlert: string | null;
  selectedAutonomyApprovalId: string | null;
  onLoadAutonomy: () => void;
  onRunAutonomyCycle: () => void;
  onSelectAutonomyApproval: (id: string | null) => void;
  onApproveAutonomy: () => void;
  onRejectAutonomy: () => void;
};

export default function ReportsIntelligenceSection({
  mlDashboard,
  mlHistory,
  mlError,
  onLoadMl,
  onRecomputeMl,
  marlOverview,
  marlRunResult,
  marlRecommendations,
  marlShadowComparison,
  marlError,
  selectedMarlSnapshotId,
  selectedMarlCandidateKey,
  onSelectMarlSnapshot,
  onSelectMarlCandidate,
  onLoadMarl,
  onRunMarl,
  onApproveMarl,
  onRejectMarl,
  onTrainMarl,
  onRunMarlShadow,
  onPromoteMarl,
  agentDashboard,
  agentError,
  onLoadAgents,
  onTriggerAgents,
  onPingAgents,
  autonomyDashboard,
  autonomyHistory,
  autonomyShadowStatus,
  autonomyError,
  autonomyLiveEvent,
  autonomyLiveAlert,
  selectedAutonomyApprovalId,
  onLoadAutonomy,
  onRunAutonomyCycle,
  onSelectAutonomyApproval,
  onApproveAutonomy,
  onRejectAutonomy,
}: Props) {
  return (
    <>
      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadMl}>
            Load ML Insights
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRecomputeMl}>
            Recompute ML Insights
          </button>
        </div>
      </section>

      {mlError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          ML warning: {mlError}
        </div>
      )}

      <MLInsightsCard data={mlDashboard} onRecompute={onRecomputeMl} />

      {marlError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          MARL warning: {marlError}
        </div>
      )}
      <MarlControlCard
        overview={marlOverview}
        runResult={marlRunResult}
        selectedSnapshotId={selectedMarlSnapshotId}
        selectedCandidateKey={selectedMarlCandidateKey}
        onSelectSnapshot={onSelectMarlSnapshot}
        onSelectCandidate={onSelectMarlCandidate}
        onLoad={onLoadMarl}
        onRun={onRunMarl}
        onApprove={onApproveMarl}
        onReject={onRejectMarl}
      />
      <MarlRecommendationPanel
        items={marlRecommendations}
        shadowComparison={marlShadowComparison}
        onTrain={onTrainMarl}
        onRunShadow={onRunMarlShadow}
        onPromote={onPromoteMarl}
      />

      {agentError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          Agent warning: {agentError}
        </div>
      )}
      <AgentCoordinationCard data={agentDashboard} onLoad={onLoadAgents} onTrigger={onTriggerAgents} onPing={onPingAgents} />

      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadAutonomy}>
            Load Autonomy Dashboard
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRunAutonomyCycle}>
            Run Autonomy Cycle
          </button>
        </div>
      </section>

      {autonomyError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          Autonomy warning: {autonomyError}
        </div>
      )}

      {autonomyLiveAlert && (
        <div className="rounded-2xl border border-emerald-300 bg-emerald-50 p-4 text-sm text-emerald-900">
          {autonomyLiveAlert}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <AutonomyDashboardCard data={autonomyDashboard} liveEvent={autonomyLiveEvent} />
        <AutonomyApprovalPanel
          items={autonomyDashboard?.pending_approvals ?? []}
          selectedId={selectedAutonomyApprovalId}
          onSelect={onSelectAutonomyApproval}
          onApprove={onApproveAutonomy}
          onReject={onRejectAutonomy}
        />
      </div>
      <AutonomyShadowStatusCard data={autonomyShadowStatus} />

      <AutonomyHistoryCard data={autonomyHistory} />
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ApprovalQueueCard
          items={autonomyDashboard?.pending_approvals ?? []}
          selectedId={selectedAutonomyApprovalId}
          onSelect={onSelectAutonomyApproval}
        />
        <ReplayHistoryCard items={autonomyHistory?.events ?? []} />
      </div>

      {mlHistory && (
        <section className="rounded-2xl border bg-white p-5 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold">ML History</h2>
          <div className="space-y-4">
            <div>
              <div className="mb-2 text-sm font-medium text-gray-600">Forecast Snapshots</div>
              <div className="space-y-2">
                {mlHistory.forecast_snapshots.map((item) => (
                  <div key={String(item.id ?? JSON.stringify(item))} className="rounded-xl border p-3 text-sm">
                    <div className="font-medium">{String(item.signal_code ?? "forecast")}</div>
                    <div className="mt-1 text-gray-600">
                      confidence {String(item.confidence ?? "n/a")} · anomaly {String(item.anomaly_score ?? "n/a")}
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div>
              <div className="mb-2 text-sm font-medium text-gray-600">Policy Tuning Snapshots</div>
              <div className="space-y-2">
                {mlHistory.tuning_snapshots.map((item) => (
                  <div key={String(item.id ?? JSON.stringify(item))} className="rounded-xl border p-3 text-sm">
                    <div className="font-medium">{String(item.action ?? "tuning")}</div>
                    <div className="mt-1 text-gray-600">
                      tuned score {String(item.tuned_score ?? "n/a")} · factor {String(item.tuning_factor ?? "n/a")}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}
    </>
  );
}

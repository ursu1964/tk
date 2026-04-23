import Header from "../components/layout/Header";
import RolloutMonitor from "../features/rollout/RolloutMonitor";

export default function RolloutMonitorPage() {
  return (
    <div className="space-y-6">
      <Header
        title="Rollout Monitor"
        subtitle="Live deployment, health, promotion-gate, observability, and rollback validation."
      />
      <RolloutMonitor />
    </div>
  );
}

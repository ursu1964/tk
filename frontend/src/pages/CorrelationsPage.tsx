import Header from "../components/layout/Header";
import CorrelationExplorer from "../features/analysis/CorrelationExplorer";

export default function CorrelationsPage() {
  return (
    <div className="space-y-6">
      <Header
        title="Correlations"
        subtitle="Dedicated workspace for incident-event correlation exploration, confidence ranking, and graph drill-down."
      />
      <CorrelationExplorer />
    </div>
  );
}

import Header from "../components/layout/Header";
import StatisticalAnalysisPanel from "../features/analysis/StatisticalAnalysisPanel";

export default function StatisticsPage() {
  return (
    <div className="space-y-6">
      <Header
        title="Statistical Analysis"
        subtitle="Confidence intervals, p-values, and outlier review for live metric series."
      />
      <StatisticalAnalysisPanel />
    </div>
  );
}

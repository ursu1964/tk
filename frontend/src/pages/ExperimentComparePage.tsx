import Header from "../components/layout/Header";
import ExperimentCompareLab from "../features/experiments/ExperimentCompareLab";

export default function ExperimentComparePage() {
  return (
    <div className="space-y-6">
      <Header
        title="Experiment Compare Lab"
        subtitle="Compare models and backtests side by side with regression detection."
      />
      <ExperimentCompareLab />
    </div>
  );
}

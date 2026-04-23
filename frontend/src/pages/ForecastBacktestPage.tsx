import Header from "../components/layout/Header";
import ForecastBacktestStudio from "../features/forecasting/ForecastBacktestStudio";

export default function ForecastBacktestPage() {
  return (
    <div className="space-y-6">
      <Header
        title="Forecast Backtest Studio"
        subtitle="Historical evaluation of predictive runs with residual plots and error curves."
      />
      <ForecastBacktestStudio />
    </div>
  );
}

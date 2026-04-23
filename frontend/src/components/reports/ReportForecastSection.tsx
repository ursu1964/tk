import type { ReportForecastSummary } from "../../types/report";

type Props = {
  data: ReportForecastSummary;
};

export default function ReportForecastSection({ data }: Props) {
  const items = [
    { label: "Predicted incidents", value: data.predicted_total_incidents },
    { label: "Predicted breaches", value: data.predicted_breaches },
    { label: "Recommended staff", value: data.recommended_staff },
    { label: "Growth risk", value: data.growth_risk },
  ];

  return (
    <section className="report-section surface-card p-5">
      <h2 className="section-header__title">Forecast Summary</h2>
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {items.map((item) => (
          <div key={item.label} className="surface-card p-3">
            <div className="metric-label">{item.label}</div>
            <div className="metric-value" style={{ fontSize: "1.4rem" }}>{item.value}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

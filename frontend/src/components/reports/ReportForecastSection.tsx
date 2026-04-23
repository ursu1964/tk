import type { ReportForecastSummary } from "../../types/report";

type Props = {
  data: ReportForecastSummary;
};

export default function ReportForecastSection({ data }: Props) {
  const items = [
    { label: "Predicted incidents", value: data.predicted_total_incidents, detail: "Expected incident volume in the next window." },
    { label: "Predicted breaches", value: data.predicted_breaches, detail: "Where the forecast thinks SLA pressure will show up." },
    { label: "Recommended staff", value: data.recommended_staff, detail: "The staffing level the model thinks will keep up." },
    { label: "Growth risk", value: data.growth_risk, detail: "How quickly the situation may worsen if left alone." },
  ];

  return (
    <section className="report-section surface-card p-5 analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Forecast Summary</div>
          <h3 className="analytics-surface__title">What the model thinks comes next</h3>
          <p className="analytics-surface__subtitle">
            These numbers translate the forecast into staffing pressure, SLA risk, and likely drift.
          </p>
        </div>
      </div>
      <div className="analytics-grid analytics-grid--2">
        {items.map((item) => (
          <div key={item.label} className="analytics-stat-card">
            <div className="analytics-stat-card__label">{item.label}</div>
            <div className="analytics-stat-card__value">{item.value}</div>
            <div className="analytics-stat-card__detail">{item.detail}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

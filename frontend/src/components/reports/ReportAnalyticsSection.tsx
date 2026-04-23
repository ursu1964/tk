import type { ReportAnalyticsSummary } from "../../types/report";

type Props = {
  data: ReportAnalyticsSummary;
};

export default function ReportAnalyticsSection({ data }: Props) {
  const items = [
    { label: "Total incidents", value: data.total_incidents, detail: "All incidents currently contributing to system pressure." },
    { label: "P1 incidents", value: data.p1_count, detail: "The tickets that matter most for service and customer impact." },
    { label: "P2 incidents", value: data.p2_count, detail: "The next tier of pressure that can still spread quickly." },
    { label: "Hotspot servers", value: data.hotspot_server_count, detail: "Servers currently carrying the most load or incident gravity." },
    { label: "Hotspot applications", value: data.hotspot_application_count, detail: "Applications with the strongest concentration of linked issues." },
    { label: "Incident waves", value: data.wave_count, detail: "Grouped bursts that suggest the system is moving in clusters." },
  ];

  return (
    <section className="report-section surface-card p-5 analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Analytics Summary</div>
          <h3 className="analytics-surface__title">What the estate looks like right now</h3>
          <p className="analytics-surface__subtitle">
            This is the operational density view, useful for spotting where pressure is concentrating.
          </p>
        </div>
      </div>
      <div className="analytics-grid analytics-grid--3">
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

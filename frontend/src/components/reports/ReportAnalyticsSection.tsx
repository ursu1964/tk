import type { ReportAnalyticsSummary } from "../../types/report";

type Props = {
  data: ReportAnalyticsSummary;
};

export default function ReportAnalyticsSection({ data }: Props) {
  const items = [
    { label: "Total incidents", value: data.total_incidents },
    { label: "P1 incidents", value: data.p1_count },
    { label: "P2 incidents", value: data.p2_count },
    { label: "Hotspot servers", value: data.hotspot_server_count },
    { label: "Hotspot applications", value: data.hotspot_application_count },
    { label: "Incident waves", value: data.wave_count },
  ];

  return (
    <section className="report-section surface-card p-5">
      <h2 className="section-header__title">Analytics Summary</h2>
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
        {items.map((item) => (
          <div key={item.label} className="surface-card p-3">
            <div className="metric-label">{item.label}</div>
            <div className="metric-value" style={{ fontSize: "1.5rem" }}>{item.value}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

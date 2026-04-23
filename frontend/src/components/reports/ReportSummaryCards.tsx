type Props = {
  totalOpenIncidents: number;
  totalSlaBreaches: number;
  totalPressure: number;
  topHotspotServer: string | null;
};

export default function ReportSummaryCards({
  totalOpenIncidents,
  totalSlaBreaches,
  totalPressure,
  topHotspotServer,
}: Props) {
  const items = [
    { label: "Open Incidents", value: totalOpenIncidents },
    { label: "SLA Breaches", value: totalSlaBreaches },
    { label: "Incident Pressure", value: totalPressure },
    { label: "Top Hotspot", value: topHotspotServer ?? "N/A" },
  ];

  return (
    <div className="report-section report-table-shell analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Executive snapshot</div>
          <h3 className="analytics-surface__title">The quick business scan</h3>
          <p className="analytics-surface__subtitle">
            These cards compress the operational story into the fastest decision-making view.
          </p>
        </div>
        <div className="analytics-legend">
          <span className="analytics-legend__item analytics-legend__item--accent">Act first</span>
          <span className="analytics-legend__item">Watch closely</span>
        </div>
      </div>
      <div className="analytics-grid analytics-grid--4">
      {items.map((item) => (
        <div key={item.label} className="analytics-stat-card">
          <div className="analytics-stat-card__label">{item.label}</div>
          <div className="analytics-stat-card__value">{item.value}</div>
        </div>
      ))}
      </div>
    </div>
  );
}

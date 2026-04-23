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
    <div className="report-section report-table-shell grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
      {items.map((item) => (
        <div key={item.label} className="surface-card p-4">
          <div className="metric-label">{item.label}</div>
          <div className="metric-value">{item.value}</div>
        </div>
      ))}
    </div>
  );
}

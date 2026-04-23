import { useEffect, useState } from "react";
import { getAnalyticsSummaryReport } from "../api/reports";
import Header from "../components/layout/Header";
import ReportHeader from "../components/reports/ReportHeader";
import ReportSummaryCards from "../components/reports/ReportSummaryCards";
import ReportPressureSection from "../components/reports/ReportPressureSection";
import ReportHotspotsSection from "../components/reports/ReportHotspotsSection";
import ReportTrendSection from "../components/reports/ReportTrendSection";
import ReportSlaSection from "../components/reports/ReportSlaSection";
import PageStateFrame from "../components/shared/PageStateFrame";
import type { AnalyticsSummaryReport } from "../types/reports";
import "../styles/print.css";

export default function ReportPreviewPage() {
  const [report, setReport] = useState<AnalyticsSummaryReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  function handlePrint() {
    window.print();
  }

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const result = await getAnalyticsSummaryReport();
        setReport(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    }
    void load();
  }, []);

  if (loading) {
    return <PageStateFrame title="Loading report preview..." description="Fetching the latest analytics summary and printable pack." />;
  }

  if (error) {
    return <PageStateFrame title="Failed to load report" description={error} tone="critical" />;
  }

  if (!report) {
    return <PageStateFrame title="No report data available" description="There is no analytics summary to render yet." />;
  }

  return (
    <div className="page-frame" style={{ display: "grid", gap: "1.5rem" }}>
      <Header
        title="Report Preview"
        subtitle="Printable analytics summary report with stable export-ready layout."
        eyebrow="Reporting workspace"
      />

      <div className="no-print flex justify-end">
        <button
          onClick={handlePrint}
          className="button-secondary"
        >
          Print Report
        </button>
      </div>
      <ReportHeader title={report.report_name} generatedAt={report.generated_at} />
      <ReportSummaryCards
        totalOpenIncidents={report.total_open_incidents}
        totalSlaBreaches={report.total_sla_breaches}
        totalPressure={report.total_pressure}
        topHotspotServer={report.top_hotspot_server}
      />
      <ReportPressureSection data={report.pressure_breakdown} />
      <ReportHotspotsSection data={report.hotspot_servers} />
      <ReportTrendSection data={report.incidents_over_time} />
      <ReportSlaSection data={report.sla_breaches} />
    </div>
  );
}

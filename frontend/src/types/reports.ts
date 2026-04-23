import type {
  HotspotServerItem,
  IncidentPressureItem,
  IncidentTrendItem,
  SlaBreachItem,
} from "./analytics";
import type { ReportPack } from "./report";

export type AnalyticsSummaryReport = {
  report_name: string;
  generated_at: string;
  total_open_incidents: number;
  total_sla_breaches: number;
  total_pressure: number;
  top_hotspot_server: string | null;
  pressure_breakdown: IncidentPressureItem[];
  hotspot_servers: HotspotServerItem[];
  incidents_over_time: IncidentTrendItem[];
  sla_breaches: SlaBreachItem[];
};

export type ReportSnapshotListItem = {
  id: string;
  report_name: string;
  report_type: string;
  generated_at: string;
  generated_by: string;
  summary_text: string | null;
};

export type ReportSnapshotRead = {
  id: string;
  report_name: string;
  report_type: string;
  generated_at: string;
  generated_by: string;
  summary_text: string | null;
  payload: AnalyticsSummaryReport | ReportPack;
};

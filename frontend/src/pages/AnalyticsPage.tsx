import { useEffect, useState } from "react";
import {
  getAnalyticsSummary,
  getAnalyticsJobStatus,
  getMlForecast,
  getObservabilityStatus,
  getHotspotServers,
  getIncidentsOverTime,
  getSlaBreaches,
  runAnalyticsJob,
} from "../api/analytics";
import Header from "../components/layout/Header";
import IncidentPressureChart from "../components/charts/IncidentPressureChart";
import SlaBreachesTable from "../components/charts/SlaBreachesTable";
import HotspotServersChart from "../components/charts/HotspotServersChart";
import IncidentsOverTimeChart from "../components/charts/IncidentsOverTimeChart";
import ObservabilityStatusCard from "../components/charts/ObservabilityStatusCard";
import type {
  AnalyticsJobStatus,
  AnalyticsSummary,
  HotspotServerItem,
  IncidentTrendItem,
  SlaBreachItem,
  MlForecast,
  ObservabilityStatus,
} from "../types/analytics";

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [breaches, setBreaches] = useState<SlaBreachItem[]>([]);
  const [hotspots, setHotspots] = useState<HotspotServerItem[]>([]);
  const [trends, setTrends] = useState<IncidentTrendItem[]>([]);
  const [jobId, setJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<AnalyticsJobStatus | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [forecast, setForecast] = useState<MlForecast | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [summaryData, breachesData, hotspotsData, trendsData, forecastData] = await Promise.all([
          getAnalyticsSummary(),
          getSlaBreaches(),
          getHotspotServers(),
          getIncidentsOverTime(),
          getMlForecast(),
        ]);
        const observabilityData = await getObservabilityStatus();

        setSummary(summaryData);
        setBreaches(breachesData);
        setHotspots(hotspotsData);
        setTrends(trendsData);
        setForecast(forecastData);
        setObservability(observabilityData);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  useEffect(() => {
    if (!jobId) {
      setJobStatus(null);
      return;
    }

    let cancelled = false;
    let intervalId = 0;

    const stopPolling = () => {
      if (intervalId) {
        window.clearInterval(intervalId);
        intervalId = 0;
      }
    };

    const interval = window.setInterval(async () => {
      try {
        const status = await getAnalyticsJobStatus(jobId);
        if (!cancelled) {
          setJobStatus(status);
          if (status.status === "completed" || status.status === "failed" || status.status === "dead_letter") {
            stopPolling();
          }
        }
      } catch {
        if (!cancelled) {
          setJobStatus((current) => current ?? null);
        }
      }
    }, 2000);

    void (async () => {
      try {
        const status = await getAnalyticsJobStatus(jobId);
        if (!cancelled) {
          setJobStatus(status);
          if (status.status === "completed" || status.status === "failed" || status.status === "dead_letter") {
            stopPolling();
          }
        }
      } catch {
        if (!cancelled) {
          setJobStatus(null);
        }
      }
    })();

    intervalId = interval;

    return () => {
      cancelled = true;
      stopPolling();
    };
  }, [jobId]);

  async function handleRunAnalyticsJob() {
    try {
      const result = await runAnalyticsJob();
      setJobId(result.job_id);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to queue analytics job");
    }
  }

  if (loading) {
    return <div className="p-6">Loading analytics...</div>;
  }

  if (error) {
    return <div className="p-6 text-red-600">Failed to load analytics: {error}</div>;
  }

  return (
    <div className="space-y-6">
      <Header
        title="Analytics Dashboard"
        subtitle="Operational analytics, SLA risk, and hotspot visibility."
      />

      <ObservabilityStatusCard data={observability} />

      {forecast && (
        <section className="rounded-2xl border bg-white p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="text-sm text-gray-500">ML Forecast</div>
              <div className="text-2xl font-bold">{forecast.trend}</div>
            </div>
            <div className="text-right text-sm text-gray-600">
              Confidence {forecast.confidence} · Peak {forecast.peak}
            </div>
          </div>
          <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Next pressure</div>
              <div className="mt-1 text-xl font-semibold">{forecast.points[0]?.value ?? forecast.peak}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Lower bound</div>
              <div className="mt-1 text-xl font-semibold">{forecast.points[0]?.lower ?? forecast.peak}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Upper bound</div>
              <div className="mt-1 text-xl font-semibold">{forecast.points[0]?.upper ?? forecast.peak}</div>
            </div>
          </div>
        </section>
      )}

      <section className="rounded-2xl border bg-white p-4 shadow-sm">
        <div className="flex flex-wrap items-center gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={handleRunAnalyticsJob}>
            Run Analytics Async
          </button>
          <div className="text-sm text-gray-600">
            {jobId ? `Job ${jobId}` : "No async analytics job queued"}
          </div>
          <div className="text-sm text-gray-600">
            Status: {jobStatus?.status ?? "idle"}
          </div>
        </div>
        {jobStatus?.error_message ? (
          <div className="mt-3 rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
            {jobStatus.error_message}
          </div>
        ) : null}
      </section>

      {summary && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-gray-500">Open Incidents</div>
            <div className="text-2xl font-bold">{summary.total_open_incidents}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-gray-500">SLA Breaches</div>
            <div className="text-2xl font-bold">{summary.total_sla_breaches}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-gray-500">Incident Pressure</div>
            <div className="text-2xl font-bold">{summary.total_pressure}</div>
          </div>
          <div className="rounded-2xl border bg-white p-4">
            <div className="text-sm text-gray-500">Top Hotspot</div>
            <div className="text-2xl font-bold">{summary.top_hotspot_server ?? "N/A"}</div>
          </div>
        </div>
      )}

      {summary && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <IncidentPressureChart data={summary.pressure_breakdown} />
          <HotspotServersChart data={hotspots} />
        </div>
      )}

      <div className="grid grid-cols-1 gap-6">
        <IncidentsOverTimeChart data={trends} />
        <SlaBreachesTable data={breaches} />
      </div>
    </div>
  );
}

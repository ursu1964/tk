import { useEffect, useState } from "react";
import { listApplications } from "../api/applications";
import Header from "../components/layout/Header";
import EmptyState from "../components/shared/EmptyState";
import ApplicationTable from "../components/applications/ApplicationTable";
import type { ApplicationRead } from "../types/application";

export default function ApplicationsPage() {
  const [rows, setRows] = useState<ApplicationRead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadToken, setReloadToken] = useState(0);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        setError(null);
        const result = await listApplications();
        setRows(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load applications");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [reloadToken]);

  if (loading) return <div>Loading applications...</div>;
  if (error)
    return (
      <div className="space-y-3">
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
        <button type="button" onClick={() => setReloadToken((value) => value + 1)} className="rounded-xl border bg-white px-4 py-2 text-sm font-medium">
          Retry
        </button>
      </div>
    );

  return (
    <div className="space-y-6">
      <Header
        title="Applications"
        subtitle="Application inventory with drill-down detail views."
      />
      {rows.length === 0 ? <EmptyState title="No applications found" description="There are no application records to display." /> : <ApplicationTable data={rows} />}
    </div>
  );
}

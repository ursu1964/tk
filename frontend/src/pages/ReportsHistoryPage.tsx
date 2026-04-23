import { useEffect, useState } from "react";
import {
  createReportPackSnapshot,
  getReportSnapshot,
  listReportSnapshots,
} from "../api/reports";
import Header from "../components/layout/Header";
import EmptyState from "../components/shared/EmptyState";
import PageStateFrame from "../components/shared/PageStateFrame";
import ReportHistoryTable from "../components/reports/ReportHistoryTable";
import ReportSnapshotDetail from "../components/reports/ReportSnapshotDetail";
import type { ReportSnapshotListItem, ReportSnapshotRead } from "../types/reports";

export default function ReportsHistoryPage() {
  const [rows, setRows] = useState<ReportSnapshotListItem[]>([]);
  const [selected, setSelected] = useState<ReportSnapshotRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadHistory() {
    const result = await listReportSnapshots();
    setRows(result);
    setError(null);
  }

  async function handleCreateSnapshot() {
    try {
      setCreating(true);
      const created = await createReportPackSnapshot();
      await loadHistory();
      const snapshot = await getReportSnapshot(created.id);
      setSelected(snapshot);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create snapshot");
    } finally {
      setCreating(false);
    }
  }

  async function handleOpen(snapshotId: string) {
    try {
      const snapshot = await getReportSnapshot(snapshotId);
      setSelected(snapshot);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to open snapshot");
    }
  }

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        await loadHistory();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load history");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  if (loading) {
    return <PageStateFrame title="Loading report history..." description="Fetching snapshot history and report evidence." />;
  }

  if (error) {
    return <PageStateFrame title="Failed to load report history" description={error} tone="critical" />;
  }

  return (
    <div className="page-frame" style={{ display: "grid", gap: "1.5rem" }}>
      <Header
        title="Report History"
        subtitle="Persisted report snapshots with reusable rendered detail."
        eyebrow="Reporting archive"
      />

      <div className="flex justify-end">
        <button
          onClick={handleCreateSnapshot}
          disabled={creating}
          className="button-secondary"
        >
          {creating ? "Creating..." : "Create Snapshot"}
        </button>
      </div>

      {error && <div className="text-red-600">{error}</div>}
      {rows.length === 0 ? (
        <EmptyState
          title="No report snapshots available"
          description="Create a snapshot to begin tracking report history and rendered evidence."
        />
      ) : (
        <ReportHistoryTable data={rows} onOpen={handleOpen} />
      )}

      {selected && <ReportSnapshotDetail snapshot={selected} />}
    </div>
  );
}

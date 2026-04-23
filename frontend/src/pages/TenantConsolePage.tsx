import { useCallback, useEffect, useRef, useState } from "react";
import { getCurrentTenant, getTenantSummary, listTenants } from "../api/tenants";
import EmptyState from "../components/shared/EmptyState";
import type { TenantRead, TenantSummary } from "../types/tenant";

export default function TenantConsolePage() {
  const [tenants, setTenants] = useState<TenantRead[]>([]);
  const [currentTenant, setCurrentTenant] = useState<TenantRead | null>(null);
  const [summary, setSummary] = useState<TenantSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const mountedRef = useRef(true);

  const load = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [tenantList, activeTenant] = await Promise.all([listTenants(), getCurrentTenant()]);
      if (!mountedRef.current) return;
      const tenantSummary = await getTenantSummary(activeTenant.tenant_id);
      if (!mountedRef.current) return;
      setTenants(tenantList);
      setCurrentTenant(activeTenant);
      setSummary(tenantSummary);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err instanceof Error ? err.message : "Failed to load tenant console");
      setTenants([]);
      setCurrentTenant(null);
      setSummary(null);
    } finally {
      if (mountedRef.current) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    void load();
    return () => {
      mountedRef.current = false;
    };
  }, [load]);

  return (
    <div className="space-y-6">
      <section className="rounded-2xl border bg-white p-6 shadow-sm">
        <div className="mb-4">
          <p className="text-sm font-medium uppercase tracking-wide text-gray-500">Internal Scaling</p>
          <h1 className="text-2xl font-semibold text-gray-900">Tenant Console</h1>
          <p className="mt-1 text-sm text-gray-600">Shared core, team-specific context, controlled customization.</p>
        </div>
        {loading ? (
          <div className="text-sm text-gray-500">Loading tenant data…</div>
        ) : error ? (
          <div className="space-y-3">
            <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
            <button
              type="button"
              onClick={() => void load()}
              className="rounded-xl border border-gray-900 bg-gray-900 px-4 py-2 text-sm font-medium text-white"
            >
              Retry
            </button>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-xl border p-4">
              <div className="text-xs uppercase text-gray-500">Current tenant</div>
              <div className="mt-1 text-lg font-semibold">{currentTenant?.display_name ?? "Unknown"}</div>
              <div className="text-sm text-gray-600">{currentTenant?.tenant_id}</div>
            </div>
            <div className="rounded-xl border p-4">
              <div className="text-xs uppercase text-gray-500">Systems</div>
              <div className="mt-1 text-lg font-semibold">{currentTenant?.config.systems.length ?? 0}</div>
              <div className="text-sm text-gray-600">Tenant-specific systems and thresholds</div>
            </div>
            <div className="rounded-xl border p-4">
              <div className="text-xs uppercase text-gray-500">Active incidents</div>
              <div className="mt-1 text-lg font-semibold">{summary?.active_incident_count ?? 0}</div>
              <div className="text-sm text-gray-600">Scoped to the selected team</div>
            </div>
          </div>
        )}
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-gray-900">Team Configuration</h2>
          <div className="mt-4 space-y-3 text-sm text-gray-700">
            <div><span className="font-medium">Environment:</span> {currentTenant?.environment ?? "local"}</div>
            <div><span className="font-medium">Allowed actions:</span> {currentTenant?.config.allowed_actions.join(", ") || "None configured"}</div>
            <div><span className="font-medium">Entropy threshold:</span> {currentTenant?.config.thresholds.entropy_high ?? "Not set"}</div>
            <div><span className="font-medium">Advisory context:</span> {Object.keys(currentTenant?.config.advisory_context ?? {}).join(", ") || "None"}</div>
          </div>
        </div>

        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-gray-900">Rollout Guidance</h2>
          <ul className="mt-4 list-disc space-y-2 pl-5 text-sm text-gray-700">
            <li>Start with a motivated SRE or DevOps pilot team.</li>
            <li>Use one local champion to validate usefulness under pressure.</li>
            <li>Keep defaults standardized and allow only controlled overrides.</li>
            <li>Expand to adjacent teams before org-wide standardization.</li>
          </ul>
        </div>
      </section>

      <section className="rounded-2xl border bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-gray-900">Tenant Inventory</h2>
        {tenants.length === 0 ? (
          <div className="mt-4">
            <EmptyState title="No tenants available" description="The tenant inventory is empty or inaccessible right now." />
          </div>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="min-w-full text-left text-sm">
              <thead className="text-xs uppercase text-gray-500">
                <tr>
                  <th className="py-2">Tenant</th>
                  <th className="py-2">Environment</th>
                  <th className="py-2">Incidents</th>
                  <th className="py-2">Approvals</th>
                </tr>
              </thead>
              <tbody>
                {tenants.map((tenant) => (
                  <tr key={tenant.tenant_id} className="border-t">
                    <td className="py-2 font-medium">{tenant.display_name}</td>
                    <td className="py-2">{tenant.environment}</td>
                    <td className="py-2">{tenant.active_incident_count}</td>
                    <td className="py-2">{tenant.approval_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

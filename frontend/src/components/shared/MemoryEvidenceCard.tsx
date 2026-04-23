import type { RetrievedMemory } from "../../types/report";

type Props = {
  memories?: RetrievedMemory[] | null;
  title?: string;
  subtitle?: string;
  emptyText?: string;
};

function formatValue(value: unknown): string {
  if (value == null) return "n/a";
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  if (Array.isArray(value)) return value.map(formatValue).filter(Boolean).join(", ");
  if (typeof value === "object") {
    const record = value as Record<string, unknown>;
    const shadow = record.shadow as Record<string, unknown> | undefined;
    const live = record.live as Record<string, unknown> | undefined;
    return (
      (typeof record.action === "string" && record.action) ||
      (typeof record.label === "string" && record.label) ||
      (typeof record.status === "string" && record.status) ||
      (typeof record.result === "string" && record.result) ||
      (shadow && typeof shadow.status === "string" && `shadow:${shadow.status}`) ||
      (live && typeof live.status === "string" && `live:${live.status}`) ||
      "n/a"
    );
  }
  return "n/a";
}

function formatScore(score: number): string {
  return `${Math.round(score * 100)}%`;
}

export default function MemoryEvidenceCard({
  memories,
  title = "Similar past cases",
  subtitle = "These are the closest matches the system found before making the current recommendation.",
  emptyText = "No similar cases were found for this ticket yet.",
}: Props) {
  const items = (memories ?? []).filter((memory): memory is RetrievedMemory => Boolean(memory));

  return (
    <section className="report-section surface-card p-5">
      <div className="mb-4">
        <h2 className="section-header__title">{title}</h2>
        <p className="section-header__subtitle">{subtitle}</p>
      </div>

      {items.length > 0 ? (
        <div className="space-y-3">
          {items.slice(0, 5).map((memory) => (
            <div key={memory.id} className="rounded-2xl border border-[var(--border)] bg-white p-4 shadow-sm">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <div className="text-sm font-semibold text-[var(--text)]">{memory.summary}</div>
                  <div className="mt-1 text-xs uppercase tracking-wide text-[var(--text-soft)]">
                    {memory.context_type} · {memory.incident_id || "unknown incident"}
                  </div>
                </div>
                <div className="flex flex-wrap gap-2">
                  <span className="project-chip">Score: {formatScore(memory.score)}</span>
                  <span className="project-chip">Source: {memory.source}</span>
                  {memory.match_type ? (
                    <span className="project-chip">Match: {memory.match_type === "semantic" ? "semantic" : "heuristic"}</span>
                  ) : null}
                  {"topic_key" in memory && memory.topic_key ? <span className="project-chip">Key: {String(memory.topic_key)}</span> : null}
                  {typeof memory.freshness === "number" ? <span className="project-chip">Freshness: {formatScore(memory.freshness)}</span> : null}
                  {memory.success === true ? <span className="project-chip">Outcome: worked</span> : null}
                  {memory.success === false ? <span className="project-chip">Outcome: caution</span> : null}
                  {memory.embedding_model ? <span className="project-chip">Model: {memory.embedding_model}</span> : null}
                </div>
              </div>
              <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
                <div>
                  <div className="metric-label">Action</div>
                  <div className="text-sm text-[var(--text-muted)]">{formatValue(memory.action)}</div>
                </div>
                <div>
                  <div className="metric-label">Result</div>
                  <div className="text-sm text-[var(--text-muted)]">{formatValue(memory.result)}</div>
                </div>
                <div>
                  <div className="metric-label">When</div>
                  <div className="text-sm text-[var(--text-muted)]">
                    {memory.created_at ? new Date(memory.created_at).toLocaleString() : "n/a"}
                  </div>
                </div>
                <div>
                  <div className="metric-label">Age</div>
                  <div className="text-sm text-[var(--text-muted)]">
                    {typeof memory.age_hours === "number" ? `${Math.round(memory.age_hours)} hours` : "n/a"}
                  </div>
                </div>
              </div>
              {memory.match_reasons.length > 0 ? (
                <div className="mt-3 flex flex-wrap gap-2">
                  {memory.match_reasons.map((reason) => (
                    <span key={`${memory.id}-${reason}`} className="rounded-full border border-[var(--border)] bg-[var(--surface-soft)] px-2 py-1 text-[11px] text-[var(--text-muted)]">
                      {reason}
                    </span>
                  ))}
                </div>
              ) : null}
            </div>
          ))}
        </div>
      ) : (
        <div className="rounded-2xl border border-dashed border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          {emptyText}
        </div>
      )}
    </section>
  );
}

type Props = {
  title: string;
  example: string;
  mistake: string;
  nextStep: string;
};

export default function ChapterCoachCard({ title, example, mistake, nextStep }: Props) {
  return (
    <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4">
      <div className="text-sm font-semibold text-[var(--text)]">{title}</div>
      <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
        <div className="rounded-xl border border-[var(--border)] bg-white p-3">
          <div className="text-[11px] uppercase tracking-wide text-[var(--text-muted)]">What happened</div>
          <div className="mt-1 text-sm text-[var(--text)]">{example}</div>
        </div>
        <div className="rounded-xl border border-[var(--border)] bg-white p-3">
          <div className="text-[11px] uppercase tracking-wide text-[var(--text-muted)]">Why it matters</div>
          <div className="mt-1 text-sm text-[var(--text)]">{mistake}</div>
        </div>
        <div className="rounded-xl border border-[var(--border)] bg-white p-3">
          <div className="text-[11px] uppercase tracking-wide text-[var(--text-muted)]">What you should do</div>
          <div className="mt-1 text-sm text-[var(--text)]">{nextStep}</div>
        </div>
      </div>
    </div>
  );
}

import type { RunbookStep } from "../../types/report";

type Props = {
  items: RunbookStep[];
};

export default function RunbookCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">SRE Runbook</h2>
      <div className="space-y-3">
        {items.map((item) => (
          <div key={item.step} className="rounded-xl border p-3">
            <div className="font-medium">{item.step}</div>
            <div className="mt-1 text-sm text-gray-600">{item.command}</div>
            <div className="mt-1 text-sm text-gray-700">{item.note}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

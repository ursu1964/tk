type Props = {
  items: string[];
};

export default function ObservabilitySummaryCard({ items }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Observability Summary</h2>
      <div className="space-y-2">
        {items.map((item) => (
          <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
            {item}
          </div>
        ))}
      </div>
    </section>
  );
}

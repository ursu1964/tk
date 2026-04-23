type Props = {
  items: string[];
};

export default function RecommendedActionsSection({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Recommended Actions</h2>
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

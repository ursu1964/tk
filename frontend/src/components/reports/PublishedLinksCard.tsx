type Props = {
  items: string[];
};

export default function PublishedLinksCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Outbound Summary</h2>

      <div className="space-y-2">
        {items.length === 0 ? (
          <div className="text-sm text-gray-500">No outbound summary available.</div>
        ) : (
          items.map((item) => (
            <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
              {item}
            </div>
          ))
        )}
      </div>
    </section>
  );
}

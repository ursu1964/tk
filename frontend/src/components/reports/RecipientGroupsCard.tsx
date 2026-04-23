import type { ReportRecipientGroup } from "../../types/report";

type Props = {
  items: ReportRecipientGroup[];
};

export default function RecipientGroupsCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Recipient / Distribution Groups</h2>

      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="text-sm text-gray-500">No recipient groups configured.</div>
        ) : (
          items.map((item) => (
            <div key={item.group_code} className="rounded-xl border p-3">
              <div className="font-medium">{item.display_name}</div>
              <div className="mt-1 text-sm text-gray-600">
                {item.group_code} · Channels: {item.allowed_channels.join(", ")}
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}

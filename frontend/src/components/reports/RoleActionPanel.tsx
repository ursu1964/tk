type Props = {
  actions: string[];
};

export default function RoleActionPanel({ actions }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Role-Gated Actions</h2>

      <div className="flex flex-wrap gap-2">
        {actions.map((action) => (
          <div key={action} className="rounded-xl border px-3 py-2 text-sm">
            {action}
          </div>
        ))}
      </div>
    </section>
  );
}

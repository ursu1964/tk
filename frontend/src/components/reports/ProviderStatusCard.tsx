type Props = {
  providerName: string;
};

export default function ProviderStatusCard({ providerName }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Provider Status</h2>
      <div className="text-sm text-gray-600">Active provider: {providerName}</div>
    </section>
  );
}

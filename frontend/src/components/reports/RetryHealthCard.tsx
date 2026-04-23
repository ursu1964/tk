import type { ReportOutboundJob } from "../../types/report";

type Props = {
  items: ReportOutboundJob[];
};

export default function RetryHealthCard({ items }: Props) {
  const retrying = items.filter((item) => item.state === "failed_retryable");
  const terminal = items.filter((item) => item.state === "failed_terminal");

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Retry Health</h2>
      <div className="space-y-2 text-sm text-gray-700">
        <div className="rounded-xl border p-3">Retryable jobs: {retrying.length}</div>
        <div className="rounded-xl border p-3">Terminal failures: {terminal.length}</div>
      </div>
    </section>
  );
}

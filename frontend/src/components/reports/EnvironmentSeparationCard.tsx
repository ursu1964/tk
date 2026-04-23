import type { EnvironmentSeparation } from "../../types/report";

type Props = {
  data: EnvironmentSeparation | null;
};

export default function EnvironmentSeparationCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Environment Separation</h2>
        <div className="text-sm text-gray-500">No environment separation data.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Environment Separation</h2>
      <div className="space-y-2 text-sm">
        <div>Current: {data.current_environment}</div>
        <div>Worker: {data.worker_environment}</div>
        <div>Foreign jobs: {data.foreign_environment_jobs}</div>
        <div>Safe to process: {data.safe_to_process ? "Yes" : "No"}</div>
      </div>
    </section>
  );
}

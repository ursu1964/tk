import type { IncidentBreachRisk } from "../../types/incident";

type Props = {
  breachRisk?: IncidentBreachRisk | null;
};

export default function IncidentBreachRiskCard({ breachRisk }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="mb-3 text-lg font-semibold">Breach Risk</h2>
      {!breachRisk ? (
        <div className="text-sm text-gray-500">No breach-risk data available.</div>
      ) : (
        <>
          <div className="text-3xl font-bold">{Math.round(breachRisk.score * 100)}%</div>
          <div className="mt-2 text-sm text-gray-600">Level: {breachRisk.label}</div>
        </>
      )}
    </section>
  );
}


import type { SelfHealingReport } from "../../types/report";

type Props = {
  data: SelfHealingReport | null;
};

export default function SelfHealingCard({ data }: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Self-Healing Audit</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No self-healing report available.</div>
      ) : (
        <>
          <div className="mb-3 flex flex-wrap items-center gap-2 text-sm font-medium text-gray-600">
            <span>Overall: {data.overall_status}</span>
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-700">
              Final: {data.final_status}
            </span>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Issue</div>
              <div className="mt-1 font-semibold">{data.detected_issue.type}</div>
              <div className="mt-1 text-gray-600">Severity: {data.detected_issue.severity}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Fix Proposal</div>
              <div className="mt-1 font-semibold">{data.fix_proposal.status}</div>
              <div className="mt-1 text-gray-600">{data.fix_proposal.target}</div>
            </div>
            <div className="rounded-xl border p-3 text-sm">
              <div className="text-gray-500">Promotion Gate</div>
              <div className="mt-1 font-semibold">{data.validation_results.promotion_gate_result}</div>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-1 gap-6 xl:grid-cols-2">
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-gray-700">Root Cause</h3>
              {data.root_cause_analysis.findings.map((item) => (
                <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                  {item}
                </div>
              ))}
            </div>
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-gray-700">Recommendations</h3>
              {data.recommendations.map((item) => (
                <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                  {item}
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 space-y-2">
            <h3 className="text-sm font-semibold text-gray-700">Workflow</h3>
            {data.workflow.map((step) => (
              <div key={step.stage} className="rounded-xl border p-3 text-sm text-gray-700">
                <div className="font-medium capitalize">
                  {step.stage}: {step.status}
                </div>
                <div className="text-gray-600">{step.evidence}</div>
              </div>
            ))}
          </div>

          <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700">
            Evidence location: {data.evidence_log.report_location}
          </div>
        </>
      )}
    </section>
  );
}

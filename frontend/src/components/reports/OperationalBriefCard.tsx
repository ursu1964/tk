import type { OperationalBrief } from "../../types/report";

type Props = {
  data: OperationalBrief;
};

export default function OperationalBriefCard({ data }: Props) {
  return (
    <section className="report-section surface-card p-5">
      <h2 className="section-header__title">Operational Brief</h2>

      <div className="space-y-4 text-sm">
        <div className="surface-card p-3">
          <div className="metric-label">Current posture</div>
          <div className="mt-1 font-medium">{data.current_posture}</div>
        </div>

        <div className="surface-card p-3">
          <div className="metric-label">Main risk drivers</div>
          <div className="mt-2 space-y-2">
            {data.main_risk_drivers.length === 0 ? (
              <div className="page-state__description">No active risk drivers identified.</div>
            ) : (
              data.main_risk_drivers.map((item) => (
                <div key={item} className="project-chip">
                  {item}
                </div>
              ))
            )}
          </div>
        </div>

        <div className="surface-card p-3">
          <div className="metric-label">Top impacted assets</div>
          <div className="mt-2 space-y-2">
            {data.top_impacted_assets.length === 0 ? (
              <div className="page-state__description">No top assets identified.</div>
            ) : (
              data.top_impacted_assets.map((item) => (
                <div key={item} className="project-chip">
                  {item}
                </div>
              ))
            )}
          </div>
        </div>

        <div className="surface-card p-3">
          <div className="metric-label">Near-term expectation</div>
          <div className="mt-1">{data.near_term_expectation}</div>
        </div>
      </div>
    </section>
  );
}

import type { ControlKpi } from "../../control/contracts";
import ControlStateBadge from "./ControlStateBadge";

type Props = {
  items: ControlKpi[];
};

export default function ControlKpiBar({ items }: Props) {
  return (
    <section className="control-kpi-grid">
      {items.map((item) => (
        <div key={item.label} className="metric-tile control-kpi-card">
          <div className="control-kpi-card__head">
            <div>
              <div className="control-kpi-card__label">{item.label}</div>
              <div className="control-kpi-card__value">{item.value}</div>
            </div>
            {item.tone ? <ControlStateBadge label={item.label} tone={item.tone} /> : null}
          </div>
          {item.hint ? <div className="control-kpi-card__hint">{item.hint}</div> : null}
        </div>
      ))}
    </section>
  );
}

import type { ReactNode } from "react";
import ControlKpiBar from "./ControlKpiBar";
import ControlStateBadge from "./ControlStateBadge";
import type { ControlKpi, ControlTone } from "../../control/contracts";

type Props = {
  title: string;
  subtitle: string;
  stateLabel?: string;
  stateTone?: ControlTone;
  kpis?: ControlKpi[];
  children: ReactNode;
};

export default function ControlPageFrame({
  title,
  subtitle,
  stateLabel,
  stateTone = "neutral",
  kpis,
  children,
}: Props) {
  return (
    <div className="space-y-6">
      <section className="control-page-hero">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="control-page-hero__eyebrow">Command and decision workspace</div>
            <h1 className="control-page-hero__title">{title}</h1>
            <p className="control-page-hero__subtitle">{subtitle}</p>
          </div>
          {stateLabel ? <ControlStateBadge label={stateLabel} tone={stateTone} /> : null}
        </div>
      </section>

      {kpis?.length ? <ControlKpiBar items={kpis} /> : null}

      {children}
    </div>
  );
}

import type { ReactNode } from "react";
import ControlStateBadge from "./ControlStateBadge";

type ActionButton = {
  label: string;
  onClick?: () => void;
  tone?: "primary" | "secondary";
  disabled?: boolean;
};

type Props = {
  title: string;
  why: string[];
  impact: string[];
  confidence: number;
  risk: string;
  consequence: string;
  actions?: ActionButton[];
  footer?: ReactNode;
};

export default function ControlDecisionCard({
  title,
  why,
  impact,
  confidence,
  risk,
  consequence,
  actions,
  footer,
}: Props) {
  return (
    <section className="decision-card">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="decision-card__eyebrow">Action</div>
          <h3 className="decision-card__title">{title}</h3>
        </div>
        <ControlStateBadge label={`Risk ${risk}`} tone={risk === "Low" ? "stable" : risk === "Medium" ? "watch" : "critical"} />
      </div>

      <div className="decision-card__grid">
        <div>
          <div className="decision-card__label">Why</div>
          <ul className="decision-card__list">
            {why.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        </div>
        <div>
          <div className="decision-card__label">Impact</div>
          <ul className="decision-card__list">
            {impact.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="decision-card__stats">
        <div className="decision-card__stat">
          <div className="decision-card__stat-label">Confidence</div>
          <div className="decision-card__stat-value">{confidence}%</div>
        </div>
        <div className="decision-card__stat">
          <div className="decision-card__stat-label">Risk</div>
          <div className="decision-card__stat-value">{risk}</div>
        </div>
        <div className="decision-card__stat">
          <div className="decision-card__stat-label">Consequence</div>
          <div className="decision-card__stat-value">{consequence}</div>
        </div>
      </div>

      {actions?.length ? (
        <div className="button-row">
          {actions.map((action) => (
            <button
              key={action.label}
              type="button"
              disabled={action.disabled}
              onClick={action.onClick}
              className={action.tone === "primary" ? "button-primary" : "button-secondary"}
            >
              {action.label}
            </button>
          ))}
        </div>
      ) : null}

      {footer ? <div style={{ marginTop: "1rem" }}>{footer}</div> : null}
    </section>
  );
}

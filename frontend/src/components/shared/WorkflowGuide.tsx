import { Link } from "react-router-dom";
import ControlSection from "../control/ControlSection";

export type WorkflowGuideStep = {
  title: string;
  detail: string;
};

type WorkflowGuideProps = {
  title: string;
  intro: string;
  steps: WorkflowGuideStep[];
  links?: Array<{ label: string; to: string }>;
  footer?: string;
};

export default function WorkflowGuide({ title, intro, steps, links, footer }: WorkflowGuideProps) {
  return (
    <ControlSection title={title} subtitle={intro}>
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        {steps.map((step, index) => (
          <div key={`${title}-${step.title}`} className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">
              {index + 1}. {step.title}
            </div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">{step.detail}</div>
          </div>
        ))}
      </div>

      {links?.length ? (
        <div className="mt-4 flex flex-wrap gap-2">
          {links.map((link) => (
            <Link key={link.to} to={link.to} className="button-secondary">
              {link.label}
            </Link>
          ))}
        </div>
      ) : null}

      {footer ? <div className="mt-3 text-sm text-[var(--text-muted)]">{footer}</div> : null}
    </ControlSection>
  );
}

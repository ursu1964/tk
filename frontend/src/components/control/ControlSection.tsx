import type { ReactNode } from "react";

type Props = {
  title: string;
  subtitle?: string;
  children: ReactNode;
};

export default function ControlSection({ title, subtitle, children }: Props) {
  return (
    <section className="control-section control-panel">
      <div className="control-section__header">
        <div>
          <h2 className="control-section__title">{title}</h2>
          {subtitle ? <p className="control-section__subtitle">{subtitle}</p> : null}
        </div>
      </div>
      {children}
    </section>
  );
}

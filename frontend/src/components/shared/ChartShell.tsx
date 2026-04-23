import type { ReactNode } from "react";

type Props = {
  title: string;
  subtitle?: string;
  children: ReactNode;
};

export default function ChartShell({ title, subtitle, children }: Props) {
  return (
    <div className="chart-shell">
      <div className="section-header">
        <div>
          <h3 className="section-header__title">{title}</h3>
          {subtitle ? <p className="section-header__subtitle">{subtitle}</p> : null}
        </div>
      </div>
      {children}
    </div>
  );
}

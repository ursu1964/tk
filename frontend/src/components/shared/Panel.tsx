import type { ReactNode } from "react";

type Props = {
  title?: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
};

export default function Panel({ title, subtitle, action, children, className = "" }: Props) {
  return (
    <section className={`surface-card shared-panel ${className}`.trim()}>
      {(title || subtitle || action) && (
        <div className="section-header">
          <div>
            {title ? <h2 className="section-header__title">{title}</h2> : null}
            {subtitle ? <p className="section-header__subtitle">{subtitle}</p> : null}
          </div>
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

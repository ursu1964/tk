import type { ReactNode } from "react";

type Props = {
  title: string;
  description?: string;
  action?: ReactNode;
  tone?: "neutral" | "warning" | "critical";
};

export default function PageStateFrame({ title, description, action, tone = "neutral" }: Props) {
  return (
    <section className={`page-state page-state--${tone}`}>
      <div>
        <h1 className="page-state__title">{title}</h1>
        {description ? <p className="page-state__description">{description}</p> : null}
      </div>
      {action ? <div>{action}</div> : null}
    </section>
  );
}

import type { ControlTone } from "../../control/contracts";

type Props = {
  label: string;
  tone?: ControlTone;
  detail?: string;
};

export default function ControlStateBadge({ label, tone = "neutral", detail }: Props) {
  return <div className={`control-state-badge control-state-badge--${tone}`}>{detail ? `${label} · ${detail}` : label}</div>;
}

type Tone = "stable" | "warning" | "critical" | "neutral";

type Props = {
  label: string;
  tone?: Tone;
};

export default function StatusPill({ label, tone = "neutral" }: Props) {
  return <span className={`status-pill status-pill--${tone}`}>{label}</span>;
}

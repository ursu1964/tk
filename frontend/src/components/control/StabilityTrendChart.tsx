type Props = {
  points: number[];
  title?: string;
};

function scalePoint(value: number, min: number, max: number, height: number) {
  if (max === min) return height / 2;
  return height - ((value - min) / (max - min)) * (height - 12) - 6;
}

export default function StabilityTrendChart({ points, title = "Entropy Timeline" }: Props) {
  const width = 640;
  const height = 220;
  const min = Math.min(0, ...points);
  const max = Math.max(3, ...points);
  const step = points.length > 1 ? width / (points.length - 1) : width;
  const path = points
    .map((point, index) => {
      const x = index * step;
      const y = scalePoint(point, min, max, height);
      return `${index === 0 ? "M" : "L"} ${x} ${y}`;
    })
    .join(" ");

  return (
    <section className="graph-container">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <div className="text-sm uppercase tracking-wide text-slate-400">{title}</div>
          <div className="text-sm text-slate-500">Green 0-1 · Yellow 1-2 · Red 2+</div>
        </div>
        <div className="text-sm text-slate-400">Trend over time</div>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="h-56 w-full">
        <rect x="0" y="0" width={width} height={height / 3} fill="rgba(16,185,129,0.08)" />
        <rect x="0" y={height / 3} width={width} height={height / 3} fill="rgba(245,158,11,0.10)" />
        <rect x="0" y={(height / 3) * 2} width={width} height={height / 3} fill="rgba(239,68,68,0.10)" />
        <path d={path} fill="none" stroke="#EF4444" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        {points.map((point, index) => {
          const x = points.length > 1 ? index * step : width / 2;
          const y = scalePoint(point, min, max, height);
          return <circle key={`${index}-${point}`} cx={x} cy={y} r="4" fill="#3B82F6" />;
        })}
      </svg>
    </section>
  );
}

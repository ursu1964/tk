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
  const areaPath = `${path} L ${points.length > 1 ? width : 0} ${height} L 0 ${height} Z`;

  return (
    <section className="graph-container analytics-surface analytics-frame">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">{title}</div>
          <h3 className="analytics-surface__title">How the system feels over time</h3>
          <p className="analytics-surface__subtitle">
            Lower is calmer, higher is hotter. The line shows whether pressure is easing or building.
          </p>
        </div>
        <div className="analytics-legend">
          <span className="analytics-legend__item">Green 0-1</span>
          <span className="analytics-legend__item">Yellow 1-2</span>
          <span className="analytics-legend__item analytics-legend__item--accent">Red 2+</span>
        </div>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="h-56 w-full">
        <defs>
          <linearGradient id="entropy-area-fill" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor="#ef4444" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#ef4444" stopOpacity="0.03" />
          </linearGradient>
          <linearGradient id="entropy-line-stroke" x1="0" x2="1">
            <stop offset="0%" stopColor="#1d4ed8" />
            <stop offset="100%" stopColor="#ef4444" />
          </linearGradient>
        </defs>
        <rect x="0" y="0" width={width} height={height / 3} fill="rgba(16,185,129,0.08)" rx="16" />
        <rect x="0" y={height / 3} width={width} height={height / 3} fill="rgba(245,158,11,0.10)" />
        <rect x="0" y={(height / 3) * 2} width={width} height={height / 3} fill="rgba(239,68,68,0.10)" rx="16" />
        <path d={areaPath} fill="url(#entropy-area-fill)" />
        <path d={path} fill="none" stroke="url(#entropy-line-stroke)" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        {points.map((point, index) => {
          const x = points.length > 1 ? index * step : width / 2;
          const y = scalePoint(point, min, max, height);
          return <circle key={`${index}-${point}`} cx={x} cy={y} r="4.5" fill="#0f172a" stroke="#ffffff" strokeWidth="1.5" />;
        })}
      </svg>
    </section>
  );
}

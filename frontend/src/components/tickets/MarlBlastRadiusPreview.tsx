type BlastNode = {
  name: string;
  delta_chaos: number;
  delta_business_impact: number;
};

type Props = {
  isVisible: boolean;
  affectedNodes: BlastNode[];
};

export default function MarlBlastRadiusPreview({ isVisible, affectedNodes }: Props) {
  if (!isVisible) return null;

  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">Expected Blast Radius / Effect</h2>
      <div className="mt-4 space-y-2">
        {affectedNodes.length === 0 ? (
          <div className="text-sm text-gray-500">No blast-radius projection available.</div>
        ) : (
          affectedNodes.map((node) => (
            <div key={node.name} className="rounded-xl border p-3 text-sm">
              <div className="font-medium">{node.name}</div>
              <div className="mt-1 text-gray-600">
                Chaos Δ {node.delta_chaos.toFixed(2)} · Business impact Δ {node.delta_business_impact.toFixed(2)}
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}


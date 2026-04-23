type Props = {
  onRelease: () => void;
  onRequestOverride: () => void;
  canRelease: boolean;
  canRequestOverride: boolean;
  role: string;
};

export default function ReleaseControlBar({
  onRelease,
  onRequestOverride,
  canRelease,
  canRequestOverride,
  role,
}: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold">Release Controls</h2>
          <div className="mt-1 text-sm text-gray-600">
            Role: {role}
          </div>
        </div>

        <div className="flex gap-3">
          <button
            className="rounded-xl border px-4 py-2 disabled:cursor-not-allowed disabled:opacity-50"
            onClick={onRelease}
            disabled={!canRelease}
          >
            Attempt Release
          </button>
          <button
            className="rounded-xl border px-4 py-2 disabled:cursor-not-allowed disabled:opacity-50"
            onClick={onRequestOverride}
            disabled={!canRequestOverride}
          >
            Request Override
          </button>
        </div>
      </div>
    </section>
  );
}

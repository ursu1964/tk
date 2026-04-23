type Props = {
  note: string | null | undefined;
  className?: string;
  label?: string;
};

export default function LearningLoopRibbon({ note, className, label = "Today's lesson" }: Props) {
  if (!note) return null;

  const ribbonClassName =
    `${className ?? "mb-4 flex items-center gap-2 rounded-full border border-amber-200 bg-amber-50/80 px-3 py-1.5 text-[11px] text-amber-900 shadow-sm"} ` +
    "learning-loop-ribbon-enter";

  return (
    <>
      <style>{`
        @keyframes learning-loop-ribbon-enter {
          from {
            opacity: 0;
            transform: translateY(-1px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .learning-loop-ribbon-enter {
          animation: learning-loop-ribbon-enter 120ms ease-out;
          will-change: opacity, transform;
        }

        @media (prefers-reduced-motion: reduce) {
          .learning-loop-ribbon-enter {
            animation: none;
          }
        }
      `}</style>
      <div className={ribbonClassName}>
      <span className="rounded-full bg-white/90 px-2 py-0.5 font-semibold uppercase tracking-wide text-amber-800">
        {label}
      </span>
      <span className="truncate">{note}</span>
      </div>
    </>
  );
}

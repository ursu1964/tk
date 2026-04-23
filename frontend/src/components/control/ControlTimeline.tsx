import type { ControlTimelineItem } from "../../control/contracts";
import ControlStateBadge from "./ControlStateBadge";

type Props = {
  items: ControlTimelineItem[];
};

export default function ControlTimeline({ items }: Props) {
  return (
    <div className="timeline-ribbon">
      {items.length === 0 ? (
        <div style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>No timeline data available.</div>
      ) : (
        items.map((item) => (
          <div key={item.id} className="timeline-ribbon__item">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="timeline-ribbon__title">{item.title}</div>
              {item.tone ? <ControlStateBadge label={item.tone} tone={item.tone} /> : null}
            </div>
            <div className="timeline-ribbon__detail">{item.detail}</div>
            {item.timestamp ? <div className="timeline-ribbon__timestamp">{item.timestamp}</div> : null}
          </div>
        ))
      )}
    </div>
  );
}

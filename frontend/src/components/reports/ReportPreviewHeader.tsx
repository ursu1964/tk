import type { ReportWindow } from "../../types/report";

type Props = {
  title: string;
  window: ReportWindow;
  preset: string;
  printMode: boolean;
  onPresetChange: (preset: string) => void;
  onTogglePrintMode: () => void;
  onPrint: () => void;
  onSaveSnapshot: () => void;
};

const PRESETS = ["24h", "7d", "30d", "90d"];

export default function ReportPreviewHeader({
  title,
  window,
  preset,
  printMode,
  onPresetChange,
  onTogglePrintMode,
  onPrint,
  onSaveSnapshot,
}: Props) {
  return (
    <section className="report-section surface-card p-5">
      <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
        <div className="space-y-2">
          <div className="page-header__eyebrow">
            {printMode ? "Print Pack" : "Report Preview"}
          </div>
          <h1 className="page-header__title">{title}</h1>
          <div className="page-header__subtitle">
            Window {window.preset} · {new Date(window.start_at).toLocaleString()} to{" "}
            {new Date(window.end_at).toLocaleString()}
          </div>
          <div className="page-header__subtitle">
            Generated {new Date(window.generated_at).toLocaleString()}
          </div>
        </div>

        <div className="no-print flex flex-wrap gap-2">
          {PRESETS.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => onPresetChange(item)}
              className={preset === item ? "button-primary" : "button-secondary"}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      <div className="no-print mt-5 flex flex-wrap gap-2">
        <button
          type="button"
          onClick={onSaveSnapshot}
          className="button-primary"
        >
          Save Snapshot
        </button>
        <button
          type="button"
          onClick={onTogglePrintMode}
          className="button-secondary"
        >
          {printMode ? "Switch to Preview" : "Switch to Print Pack"}
        </button>
        <button
          type="button"
          onClick={onPrint}
          className="button-primary"
        >
          Print
        </button>
      </div>
    </section>
  );
}

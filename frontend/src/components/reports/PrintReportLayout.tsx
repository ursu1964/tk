import type { ReactNode } from "react";

type Props = {
  children: ReactNode;
  printMode: boolean;
};

export default function PrintReportLayout({ children, printMode }: Props) {
  return (
    <div className={printMode ? "report-page space-y-6 bg-white text-black" : "report-page space-y-6"}>
      {children}
    </div>
  );
}

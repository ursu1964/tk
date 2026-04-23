export type ControlTone = "neutral" | "stable" | "watch" | "warning" | "critical";

export type ControlKpi = {
  label: string;
  value: string | number;
  hint?: string;
  tone?: ControlTone;
};

export type ControlDecision = {
  id: string;
  title: string;
  why: string[];
  impact: string[];
  confidence: number;
  risk: string;
  consequence: string;
};

export type ControlTimelineItem = {
  id: string;
  title: string;
  detail: string;
  timestamp?: string;
  tone?: ControlTone;
};

export type ControlMachinePhase = "idle" | "loading" | "ready" | "error";

export type ControlPageMachine = {
  id: string;
  initial: ControlMachinePhase;
  states: Record<ControlMachinePhase, Record<string, ControlMachinePhase>>;
};

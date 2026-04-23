import type { ControlMachinePhase, ControlPageMachine } from "./contracts";

export type ControlMachineEvent = "LOAD" | "RESOLVE" | "REJECT" | "RETRY" | "REFRESH";

const coreStates: ControlPageMachine["states"] = {
  idle: {
    LOAD: "loading",
  },
  loading: {
    RESOLVE: "ready",
    REJECT: "error",
  },
  ready: {
    REFRESH: "loading",
    LOAD: "loading",
  },
  error: {
    RETRY: "loading",
    LOAD: "loading",
  },
};

export const controlPageMachines = {
  commandCenter: {
    id: "commandCenter",
    initial: "loading",
    states: coreStates,
  },
  incidentAnalysis: {
    id: "incidentAnalysis",
    initial: "loading",
    states: coreStates,
  },
  advisory: {
    id: "advisory",
    initial: "loading",
    states: coreStates,
  },
  systemStability: {
    id: "systemStability",
    initial: "loading",
    states: coreStates,
  },
  auditReplay: {
    id: "auditReplay",
    initial: "loading",
    states: coreStates,
  },
} satisfies Record<string, ControlPageMachine>;

export function transitionControlPhase(phase: ControlMachinePhase, event: ControlMachineEvent): ControlMachinePhase {
  return controlPageMachines.commandCenter.states[phase][event] ?? phase;
}

export function canRenderControlData(phase: ControlMachinePhase): boolean {
  return phase === "ready";
}

export function canRetryControlLoad(phase: ControlMachinePhase): boolean {
  return phase === "error";
}

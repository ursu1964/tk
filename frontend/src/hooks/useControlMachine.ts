import { useState } from "react";
import { transitionControlPhase, type ControlMachineEvent, type ControlMachinePhase } from "../control";

export function useControlMachine(initialPhase: ControlMachinePhase = "idle") {
  const [phase, setPhase] = useState<ControlMachinePhase>(initialPhase);

  function send(event: ControlMachineEvent) {
    setPhase((current) => transitionControlPhase(current, event));
  }

  function reset(nextPhase: ControlMachinePhase = initialPhase) {
    setPhase(nextPhase);
  }

  return { phase, send, reset };
}

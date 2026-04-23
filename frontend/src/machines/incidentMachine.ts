import { createMachine } from "../lib/xstate";

type IncidentContext = {
  incident: string | null;
};

export const incidentMachine = createMachine<IncidentContext>({
  id: "incident",
  context: {
    incident: null,
  },
  initial: "loading",
  states: {
    loading: {
      invoke: {
        src: "loadIncident",
        onDone: {
          target: "ready",
        },
      },
    },
    ready: {
      on: {
        REFRESH: "loading",
      },
    },
  },
});

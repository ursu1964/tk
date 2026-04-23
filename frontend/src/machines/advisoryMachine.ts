import { assign, createMachine } from "../lib/xstate";

type AdvisoryContext = {
  decision: string | null;
  simulationVisible: boolean;
};

export const advisoryMachine = createMachine<AdvisoryContext>({
  id: "advisory",
  context: {
    decision: null,
    simulationVisible: false,
  },
  initial: "loading",
  states: {
    loading: {
      on: {
        RESOLVE: "ready",
        REJECT: "error",
      },
    },
    ready: {
      on: {
        SIMULATE: {
          actions: assign<AdvisoryContext>({
            simulationVisible: true,
          }),
        },
        APPROVE: "approved",
        REJECT: "rejected",
        REFRESH: "loading",
      },
    },
    approved: {
      on: {
        REFRESH: "loading",
      },
    },
    rejected: {
      on: {
        REFRESH: "loading",
      },
    },
    error: {
      on: {
        RETRY: "loading",
      },
    },
  },
});

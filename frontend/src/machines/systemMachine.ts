import { createMachine } from "../lib/xstate";

type SystemContext = {
  connection: "disconnected" | "connecting" | "active";
  lastEvent: string | null;
};

export const systemMachine = createMachine<SystemContext>({
  id: "system",
  context: {
    connection: "disconnected",
    lastEvent: null,
  },
  initial: "connecting",
  states: {
    connecting: {
      on: {
        WS_CONNECTED: "active",
      },
    },
    active: {
      on: {
        EVENT_RECEIVED: "active",
        WS_DISCONNECTED: "connecting",
      },
    },
  },
});

import { describe, expect, it } from "vitest";
import { buildRuntimeEventsUrl, isAutonomyRuntimeEvent } from "./useRuntimeEvents";

describe("runtime events helpers", () => {
  it("builds a websocket URL for the runtime event stream", () => {
    const url = buildRuntimeEventsUrl();
    expect(url).toContain("/runtime/events/ws");
    expect(url.startsWith("ws://") || url.startsWith("wss://")).toBe(true);
  });

  it("recognizes autonomy events", () => {
    expect(isAutonomyRuntimeEvent("DecisionReady")).toBe(true);
    expect(isAutonomyRuntimeEvent("SomethingElse")).toBe(false);
  });
});

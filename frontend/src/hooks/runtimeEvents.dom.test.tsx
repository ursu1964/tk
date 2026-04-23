import { act, render } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { type RuntimeEventConnectionState, useRuntimeEvents } from "./useRuntimeEvents";

type MockSocketInstance = {
  url: string;
  onopen: ((event: Event) => void) | null;
  onmessage: ((event: MessageEvent) => void) | null;
  onerror: ((event: Event) => void) | null;
  onclose: ((event: CloseEvent) => void) | null;
  close: () => void;
};

class MockWebSocket implements MockSocketInstance {
  static instances: MockSocketInstance[] = [];

  url: string;
  onopen: ((event: Event) => void) | null = null;
  onmessage: ((event: MessageEvent) => void) | null = null;
  onerror: ((event: Event) => void) | null = null;
  onclose: ((event: CloseEvent) => void) | null = null;

  constructor(url: string) {
    this.url = url;
    MockWebSocket.instances.push(this);
    queueMicrotask(() => {
      this.onopen?.(new Event("open"));
    });
  }

  close() {
    this.onclose?.({ type: "close", code: 1000, reason: "", wasClean: true } as CloseEvent);
  }
}

function TestHarness({ onState }: { onState: (state: RuntimeEventConnectionState) => void }) {
  useRuntimeEvents(() => undefined, onState);
  return null;
}

describe("useRuntimeEvents reconnect handling", () => {
  beforeEach(() => {
    MockWebSocket.instances = [];
    vi.stubGlobal("WebSocket", MockWebSocket as unknown as typeof WebSocket);
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("reconnects after close and reports connection state changes", async () => {
    const states: RuntimeEventConnectionState[] = [];

    render(<TestHarness onState={(state) => states.push(state)} />);

    await act(async () => {
      await Promise.resolve();
    });

    expect(MockWebSocket.instances).toHaveLength(1);
    expect(states).toContain("connected");

    MockWebSocket.instances[0].onclose?.({ type: "close", code: 1000, reason: "", wasClean: true } as CloseEvent);

    expect(states).toContain("disconnected");

    await act(async () => {
      vi.advanceTimersByTime(1000);
      await Promise.resolve();
    });

    expect(MockWebSocket.instances).toHaveLength(2);
    expect(states.filter((state) => state === "connected").length).toBeGreaterThan(1);
  });

  it("reports an error state when the socket emits an error", async () => {
    const states: RuntimeEventConnectionState[] = [];

    render(<TestHarness onState={(state) => states.push(state)} />);

    await act(async () => {
      await Promise.resolve();
    });

    expect(MockWebSocket.instances).toHaveLength(1);

    MockWebSocket.instances[0].onerror?.(new Event("error"));

    expect(states).toContain("error");
  });
});

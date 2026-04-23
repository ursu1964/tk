import "@testing-library/jest-dom/vitest";
import { afterEach } from "vitest";
import { cleanup } from "@testing-library/react";

afterEach(() => {
  cleanup();
});

if (typeof window !== "undefined" && typeof window.WebSocket === "undefined") {
  class TestWebSocket {
    static CONNECTING = 0;
    static OPEN = 1;
    static CLOSING = 2;
    static CLOSED = 3;

    onopen: ((event: Event) => void) | null = null;
    onmessage: ((event: MessageEvent) => void) | null = null;
    onerror: ((event: Event) => void) | null = null;
    onclose: ((event: CloseEvent) => void) | null = null;

    readyState = TestWebSocket.OPEN;

    constructor() {
      queueMicrotask(() => {
        this.onopen?.(new Event("open"));
      });
    }

    close() {
      this.readyState = TestWebSocket.CLOSED;
      this.onclose?.({ type: "close", code: 1000, reason: "", wasClean: true } as CloseEvent);
    }

    send() {}
  }

  Object.defineProperty(window, "WebSocket", {
    value: TestWebSocket,
    writable: true,
  });
  Object.defineProperty(globalThis, "WebSocket", {
    value: TestWebSocket,
    writable: true,
  });
}

import { useEffect } from "react";
import { getAbsoluteApiBaseUrl } from "../api/base";

export type RuntimeEventPayload = {
  event_type?: string;
  event_id?: string;
  id?: string;
  timestamp?: string;
  environment?: string;
  anchors?: Record<string, unknown>;
  status?: string;
  metadata?: Record<string, unknown>;
  data?: Record<string, unknown>;
  created_at?: string;
};

export type RuntimeEventConnectionState = "connecting" | "connected" | "disconnected" | "error";

export function buildRuntimeEventsUrl(): string {
  const url = new URL(getAbsoluteApiBaseUrl());
  url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
  url.pathname = "/runtime/events/ws";
  url.search = "";
  return url.toString();
}

export function useRuntimeEvents(
  onEvent: (event: RuntimeEventPayload) => void,
  onConnectionStateChange?: (state: RuntimeEventConnectionState) => void,
) {
  useEffect(() => {
    let active = true;
    let socket: WebSocket | null = null;
    let retryTimer: number | null = null;
    let retryCount = 0;

    const connect = () => {
      if (!active) return;
      onConnectionStateChange?.(retryCount === 0 ? "connecting" : "disconnected");
      socket = new WebSocket(buildRuntimeEventsUrl());

      socket.onopen = () => {
        retryCount = 0;
        onConnectionStateChange?.("connected");
      };

      socket.onmessage = (message) => {
        try {
          onEvent(JSON.parse(message.data) as RuntimeEventPayload);
        } catch {
          // ignore malformed payloads
        }
      };

      socket.onerror = () => {
        onConnectionStateChange?.("error");
      };

      socket.onclose = () => {
        if (!active) return;
        onConnectionStateChange?.("disconnected");
        const delay = Math.min(1000 * 2 ** retryCount, 10000);
        retryCount += 1;
        retryTimer = window.setTimeout(connect, delay);
      };
    };

    connect();

    return () => {
      active = false;
      if (retryTimer != null) {
        window.clearTimeout(retryTimer);
      }
      socket?.close();
    };
  }, [onConnectionStateChange, onEvent]);
}

export function isAutonomyRuntimeEvent(eventType?: string | null): boolean {
  if (!eventType) return false;
  return (
    eventType === "DecisionProposed" ||
    eventType === "DecisionReady" ||
    eventType === "PredictiveInsightReady" ||
    eventType === "ControlActionPendingApproval" ||
    eventType === "ControlActionRejected" ||
    eventType === "ControlActionCompleted" ||
    eventType === "ControlActionRolledBack" ||
    eventType === "SimulationCompleted" ||
    eventType === "ChaosTestResult" ||
    eventType === "ReplayExecuted" ||
    eventType === "ActionBlocked" ||
    eventType === "ActionPendingApproval" ||
    eventType === "ActionExecuted" ||
    eventType === "ActionFailed" ||
    eventType === "AnalysisStarted" ||
    eventType === "AnalysisCompleted" ||
    eventType.startsWith("Analysis.Job.") ||
    eventType.startsWith("Queue.Job.") ||
    eventType.startsWith("Worker.")
  );
}

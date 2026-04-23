import { describe, expect, it } from "vitest";
import { readForecastingQueryState } from "./forecastingQuery";

describe("forecasting query parsing", () => {
  it("reads query state from the URL", () => {
    const state = readForecastingQueryState(
      new URLSearchParams(
        "incidentId=inc-123&scenarioCode=silent_degradation&scenarioDescription=Drift&steps=12&chaosIntensity=0.8&predictiveRunId=run-9&tenant_id=team-a",
      ),
    );

    expect(state).toMatchObject({
      incidentId: "inc-123",
      scenarioCode: "silent_degradation",
      scenarioDescription: "Drift",
      steps: 12,
      chaosIntensity: 0.8,
      predictiveRunId: "run-9",
      tenantId: "team-a",
    });
  });

  it("falls back on invalid values", () => {
    const fallback = readForecastingQueryState(new URLSearchParams("scenarioCode=unknown&steps=bad&chaosIntensity=bad"));
    expect(fallback.scenarioCode).toBe("cascade_failure");
    expect(fallback.steps).toBe(8);
    expect(fallback.chaosIntensity).toBe(0.55);
  });
});

import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import ForecastingPage from "../ForecastingPage";

const listIncidentsMock = vi.hoisted(() => vi.fn());
const getIncidentMock = vi.hoisted(() => vi.fn());
const getPredictiveRunsMock = vi.hoisted(() => vi.fn());
const getPredictiveRunMock = vi.hoisted(() => vi.fn());
const queuePredictiveScenarioMock = vi.hoisted(() => vi.fn());
const getPredictiveJobStatusMock = vi.hoisted(() => vi.fn());
const getPredictiveJobResultMock = vi.hoisted(() => vi.fn());

vi.mock("../../hooks/useRuntimeEvents", () => ({
  useRuntimeEvents: vi.fn(),
  isAutonomyRuntimeEvent: () => false,
}));

vi.mock("../../api/incidents", () => ({
  listIncidents: listIncidentsMock,
  getIncident: getIncidentMock,
}));

vi.mock("../../api/predictive", () => ({
  getPredictiveRuns: getPredictiveRunsMock,
  getPredictiveRun: getPredictiveRunMock,
  queuePredictiveScenario: queuePredictiveScenarioMock,
  getPredictiveJobStatus: getPredictiveJobStatusMock,
  getPredictiveJobResult: getPredictiveJobResultMock,
}));

describe("ForecastingPage", () => {
  beforeEach(() => {
    listIncidentsMock.mockReset();
    getIncidentMock.mockReset();
    getPredictiveRunsMock.mockReset();
    getPredictiveRunMock.mockReset();
    queuePredictiveScenarioMock.mockReset();
    getPredictiveJobStatusMock.mockReset();
    getPredictiveJobResultMock.mockReset();
  });

  it("shows loading first and then hydrates the selected incident from the query string", async () => {
    let resolveIncidents: (value: unknown) => void = () => {};
    const incidentsPromise = new Promise((resolve) => {
      resolveIncidents = resolve;
    });

    listIncidentsMock.mockReturnValueOnce(incidentsPromise);
    getPredictiveRunsMock.mockResolvedValue([]);
    getIncidentMock.mockImplementation(async (id: string) => ({
      sys_id: id,
      number: id.toUpperCase(),
      short_description: `Incident ${id}`,
      priority: 2,
      state: "open",
      execution_context: {
        environment: "prod",
        cmdb_ci: "ci-1",
        related_servers: [],
        related_applications: [],
        related_events: [],
        correlation_id: null,
      },
    }));

    render(
      <MemoryRouter
        initialEntries={["/forecasting?incidentId=inc-2&scenarioCode=silent_degradation&steps=12&chaosIntensity=0.8"]}
        future={{ v7_startTransition: true, v7_relativeSplatPath: true }}
      >
        <Routes>
          <Route path="/forecasting" element={<ForecastingPage />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText("Loading forecasting...")).toBeInTheDocument();

    resolveIncidents([
      { sys_id: "inc-1", number: "INC-1", short_description: "First", priority: 1, state: "open" },
      { sys_id: "inc-2", number: "INC-2", short_description: "Second", priority: 2, state: "open" },
    ]);

    await waitFor(() => {
      expect(screen.getByText("Forecasting")).toBeInTheDocument();
    });

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /INC-2/ })).toHaveClass("border-slate-900");
    });
    expect(screen.getAllByText("Silent Degradation").length).toBeGreaterThan(0);
  });
});

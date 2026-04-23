import { render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import ApplicationDetailPage from "../ApplicationDetailPage";
import IncidentDetailPage from "../IncidentDetailPage";
import ServerDetailPage from "../ServerDetailPage";

const useParamsMock = vi.hoisted(() => vi.fn());
const useNavigateMock = vi.hoisted(() => vi.fn());

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return {
    ...actual,
    useParams: useParamsMock,
    useNavigate: () => useNavigateMock,
  };
});

vi.mock("../../api/applications", () => ({
  getApplication: vi.fn(),
}));

vi.mock("../../api/servers", () => ({
  getServer: vi.fn(),
}));

vi.mock("../../api/incidents", () => ({
  getIncident: vi.fn(),
}));

vi.mock("../../api/decisions", () => ({
  getIncidentDecision: vi.fn(),
}));

describe("detail pages", () => {
  beforeEach(() => {
    useParamsMock.mockReset();
    useNavigateMock.mockReset();
  });

  it("shows an error instead of hanging when application id is missing", async () => {
    useParamsMock.mockReturnValue({});
    render(<ApplicationDetailPage />);

    await waitFor(() => {
      expect(screen.getByText("Application id is missing.")).toBeInTheDocument();
    });
    expect(screen.queryByText("Loading application detail...")).not.toBeInTheDocument();
  });

  it("shows an error instead of hanging when server id is missing", async () => {
    useParamsMock.mockReturnValue({});
    render(<ServerDetailPage />);

    await waitFor(() => {
      expect(screen.getByText("Server id is missing.")).toBeInTheDocument();
    });
    expect(screen.queryByText("Loading server detail...")).not.toBeInTheDocument();
  });

  it("shows an error instead of hanging when incident id is missing", async () => {
    useParamsMock.mockReturnValue({});
    render(<IncidentDetailPage />);

    await waitFor(() => {
      expect(screen.getByText("Incident id is missing.")).toBeInTheDocument();
    });
    expect(screen.queryByText("Loading incident detail...")).not.toBeInTheDocument();
  });
});

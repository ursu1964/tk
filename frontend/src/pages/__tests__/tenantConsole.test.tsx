import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import TenantConsolePage from "../TenantConsolePage";

const listTenantsMock = vi.hoisted(() => vi.fn());
const getCurrentTenantMock = vi.hoisted(() => vi.fn());
const getTenantSummaryMock = vi.hoisted(() => vi.fn());

vi.mock("../../api/tenants", () => ({
  listTenants: listTenantsMock,
  getCurrentTenant: getCurrentTenantMock,
  getTenantSummary: getTenantSummaryMock,
}));

describe("TenantConsolePage", () => {
  it("shows a retryable error state when tenant loading fails", async () => {
    listTenantsMock.mockRejectedValueOnce(new Error("tenant fetch failed"));
    getCurrentTenantMock.mockResolvedValue({ tenant_id: "team-a" });
    getTenantSummaryMock.mockResolvedValue({});

    render(<TenantConsolePage />);

    await waitFor(() => {
      expect(screen.getByText("tenant fetch failed")).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument();
  });

  it("renders an empty inventory state when no tenants exist", async () => {
    listTenantsMock.mockResolvedValueOnce([]);
    getCurrentTenantMock.mockResolvedValueOnce({
      tenant_id: "team-a",
      display_name: "Team A",
      environment: "prod",
      config: { systems: [], allowed_actions: [], thresholds: {}, advisory_context: {} },
    });
    getTenantSummaryMock.mockResolvedValueOnce({ active_incident_count: 0 });

    render(<TenantConsolePage />);

    await waitFor(() => {
      expect(screen.getByText("No tenants available")).toBeInTheDocument();
    });
  });
});

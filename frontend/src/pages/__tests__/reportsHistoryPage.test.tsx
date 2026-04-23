import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import ReportsHistoryPage from "../ReportsHistoryPage";

const listReportSnapshotsMock = vi.hoisted(() => vi.fn());
const createReportPackSnapshotMock = vi.hoisted(() => vi.fn());
const getReportSnapshotMock = vi.hoisted(() => vi.fn());

vi.mock("../../api/reports", () => ({
  listReportSnapshots: listReportSnapshotsMock,
  createReportPackSnapshot: createReportPackSnapshotMock,
  getReportSnapshot: getReportSnapshotMock,
}));

describe("ReportsHistoryPage", () => {
  it("shows an empty state when there are no snapshots", async () => {
    listReportSnapshotsMock.mockResolvedValueOnce([]);

    render(<ReportsHistoryPage />);

    await waitFor(() => {
      expect(screen.getByText("No report snapshots available")).toBeInTheDocument();
    });
    expect(screen.getByText("Create a snapshot to begin tracking report history and rendered evidence.")).toBeInTheDocument();
  });
});

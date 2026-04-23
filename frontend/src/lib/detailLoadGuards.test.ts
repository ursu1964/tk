import { describe, expect, it } from "vitest";
import { hasRouteId, missingRouteIdMessage } from "./detailLoadGuards";

describe("detail load guards", () => {
  it("accepts a non-empty route id", () => {
    expect(hasRouteId("abc")).toBe(true);
  });

  it("rejects empty or missing route ids", () => {
    expect(hasRouteId("")).toBe(false);
    expect(hasRouteId(null)).toBe(false);
  });

  it("builds a consistent missing-id message", () => {
    expect(missingRouteIdMessage("Application")).toBe("Application id is missing.");
  });
});

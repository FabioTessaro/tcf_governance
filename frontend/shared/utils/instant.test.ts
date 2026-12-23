import { describe, expect, it } from "vitest";

import { toInstant } from "./instant";

describe("toInstant", () => {
  it("reads a site datetime on the device's clock", () => {
    const local = new Date(2026, 11, 20, 9, 30, 0);
    expect(toInstant("2026-12-20 09:30:00")).toBe(local.toISOString());
    expect(toInstant("2026-12-20T09:30:00")).toBe(local.toISOString());
  });

  it("keeps nothing as nothing", () => {
    expect(toInstant(null)).toBeNull();
    expect(toInstant("")).toBeNull();
    expect(toInstant("not a date")).toBeNull();
  });
});

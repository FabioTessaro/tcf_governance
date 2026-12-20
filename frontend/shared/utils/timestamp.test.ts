import { describe, expect, it } from "vitest";

import { formatTimestamp } from "./timestamp";

describe("formatTimestamp", () => {
  it("writes the date and the time to the minute in the reader's format", () => {
    expect(formatTimestamp("2026-12-20T12:04:31.123", "en-GB")).toBe("20/12/2026 12:04");
    expect(formatTimestamp("2026-12-20 08:15:00", "en-GB")).toBe("20/12/2026 08:15");
  });

  it("writes a date alone, and nothing for no value", () => {
    expect(formatTimestamp("2026-12-20", "en-GB")).toBe("20/12/2026");
    expect(formatTimestamp(null, "en-GB")).toBe("");
  });
});

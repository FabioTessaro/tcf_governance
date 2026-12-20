import { describe, expect, it } from "vitest";

import { MiB, formatMiB } from "./size";

describe("formatMiB", () => {
  it("writes bytes as MiB with one decimal at most", () => {
    expect(formatMiB(25 * MiB, "en")).toBe("25 MiB");
    expect(formatMiB(1.25 * MiB, "en")).toBe("1.3 MiB");
    expect(formatMiB(2.5 * MiB, "it")).toBe("2,5 MiB");
  });
});

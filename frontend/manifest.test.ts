import { describe, expect, it } from "vitest";

import manifest from "./manifest";

describe("manifest of tcf_governance", () => {
  it("uses the app name as id (CT-REG-003)", () => {
    expect(manifest.id).toBe("tcf_governance");
  });
  it("has its own base path", () => {
    expect(manifest.basePath).toBe("/tcf-governance");
  });
});

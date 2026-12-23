import { describe, expect, it } from "vitest";

import manifest, { homeRoute } from "./manifest";

describe("manifest of tcf_governance", () => {
  it("uses the app name as id (CT-REG-003)", () => {
    expect(manifest.id).toBe("tcf_governance");
  });
  it("has its own base path, not /app (SYS-ACC-007)", () => {
    expect(manifest.basePath).toBe("/governance");
  });
  it("names a route for every navigation entry (FE-SHELL-002)", () => {
    const names = new Set(manifest.routes.map((route) => route.name));
    const entries = manifest.navigation.flatMap((entry) =>
      "items" in entry ? entry.items : [entry],
    );
    for (const entry of entries) expect(names).toContain(entry.to);
  });
  it("opens the first page the user's roles reach", () => {
    expect(homeRoute(["Auditor"])).toBe("governance-audit-trail");
    expect(homeRoute(["Security Manager"])).toBe("governance-classification-levels");
    expect(homeRoute(["Party Manager"])).toBe("governance-parties");
    expect(homeRoute(["Access Manager"])).toBe("governance-accounts");
    expect(homeRoute(["Integration Manager"])).toBe("governance-integration-clients");
    expect(homeRoute(["Platform Administrator"])).toBe("governance-platform-settings");
    expect(homeRoute(["Data Protection Officer"])).toBe("governance-privacy-requests");
    expect(homeRoute(["Records Manager"])).toBe("governance-retention-classes");
  });
  it("opens only for the governance roles, never for everyone (SYS-APP-010)", () => {
    expect(manifest.roles).not.toContain("All");
    expect(manifest.roles).not.toContain("Guest");
  });
  it("gives every page but My data its roles (FE-SHELL-002)", () => {
    const open = manifest.routes
      .filter((route) => route.component && !route.meta?.roles)
      .map((route) => route.name);
    expect(open).toEqual(["governance-my-data"]);
  });
  it("shows a sidebar entry to exactly the roles its page admits (FE-SHELL-002)", () => {
    const byName = new Map(manifest.routes.map((route) => [route.name, route.meta?.roles]));
    const entries = manifest.navigation.flatMap((entry) =>
      "items" in entry ? entry.items : [entry],
    );
    for (const entry of entries)
      expect([...(entry.roles ?? [])].sort(), entry.to).toEqual(
        [...((byName.get(entry.to) as string[] | undefined) ?? [])].sort(),
      );
  });
});

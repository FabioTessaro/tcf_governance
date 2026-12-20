// Governance's main journeys (TST-E2E-002), as the accounts of the
// governance seed (tcf_governance_shared/seed.py) and core's employee, who has
// no governance role: an Auditor lands on the audit trail and exports it
// (SEC-AUD-011); a Party Manager lands on the party directory and adds an
// identifier type (DOM-PTY-011); the employee's direct link shows not found
// (FE-SHELL-006).
import { expect, test, type Page } from "@playwright/test";

import app from "../../../locales/en.json" with { type: "json" };
import audit from "../../../features/audit_trail/locales/en.json" with { type: "json" };
import references from "../../../features/reference_lists/locales/en.json" with { type: "json" };

const password = process.env.E2E_PASSWORD ?? "Tolerance-Lathe-42-Granite"; // gitleaks:allow (synthetic, test sites only)
const trail = audit.tcf_governance.audit_trail;
const lists = references.tcf_governance.reference_lists;

/** Sign EMAIL in on the portal's login page, then open PATH. */
async function signIn(page: Page, email: string, path: string): Promise<void> {
  await page.goto(`/portal/login?redirect=${encodeURIComponent(path)}`);
  await page.locator("input[autocomplete=username], input[type=email]").first().fill(email);
  await page.locator("input[autocomplete=current-password]").fill(password);
  await Promise.all([
    page.waitForURL((url) => !url.pathname.endsWith("/login")),
    page.locator("form button[type=submit]").click(),
  ]);
}

test("an Auditor lands on the audit trail and exports what it shows", async ({ page }) => {
  await signIn(page, "e2e.auditor@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/audit-trail$/);
  await expect(page.getByRole("heading", { level: 1, name: trail.title })).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: trail.export }).click();
  expect((await download).suggestedFilename()).toMatch(/^audit-trail-.*\.csv$/);
});

test("a Party Manager adds an identifier type", async ({ page }) => {
  await signIn(page, "e2e.partymanager@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/parties$/);
  await page.goto("/portal/governance/identifier-types");
  const code = `e2e_${test.info().project.name.replace(/\W/g, "_")}_${Date.now()}`;
  await page.getByRole("button", { name: lists.identifier_types.new }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("textbox", { name: lists.fields.code }).fill(code);
  await drawer.getByRole("textbox", { name: lists.fields.label }).fill(`E2E ${code}`);
  await drawer.getByRole("button", { name: app.tcf_governance.common.save }).click();
  await expect(drawer).toBeHidden();
  await expect(page.getByText(code).first()).toBeVisible();
});

test("a user without a governance role is shown not found", async ({ page }) => {
  await signIn(page, "e2e.employee@example.com", "/governance/audit-trail");
  await expect(page).toHaveURL(/\/portal\/governance\/audit-trail$/);
  await expect(page.getByRole("heading", { level: 1, name: trail.title })).toHaveCount(0);
});

// Governance's administration journeys (TST-E2E-002), as the accounts of the
// governance seed (tcf_governance_shared/seed.py): an Access Manager creates
// an internal account and grants it a role (SEC-BASE-010); an Integration
// Manager rotates a client's key and sees the secret once (BE-API-013,
// SEC-OBS-005); a Security Manager tightens a file policy and resets it
// (BE-FILE-006); an Auditor reads the integration clients with nothing to
// change (SYS-APP-010).
import { expect, test, type Page } from "@playwright/test";

import app from "../../../locales/en.json" with { type: "json" };
import access from "../../../features/access_management/locales/en.json" with { type: "json" };
import files from "../../../features/file_controls/locales/en.json" with { type: "json" };
import clients from "../../../features/integration_clients/locales/en.json" with { type: "json" };

const password = process.env.E2E_PASSWORD ?? "Tolerance-Lathe-42-Granite"; // gitleaks:allow (synthetic, test sites only)
const accounts = access.tcf_governance.access_management;
const keys = clients.tcf_governance.integration_clients.keys;
const policies = files.tcf_governance.file_controls;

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

/** Run the row action LABEL of the row holding TEXT: its own button, or in its menu. */
async function rowAction(page: Page, text: string, label: string): Promise<void> {
  const row = page.getByRole("row").filter({ hasText: text }).first();
  await expect(row).toBeVisible();
  const direct = row.getByRole("button", { name: label, exact: true });
  if (await direct.count()) {
    await direct.click();
    return;
  }
  await row.getByRole("button", { name: /^More actions/ }).click();
  await page.getByRole("menuitem", { name: label }).click();
}

test("an Access Manager creates an account and grants it a role", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "row actions are cards on phones");
  await signIn(page, "e2e.accessmanager@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/accounts$/);
  const email = `e2e.new.${info.project.name.replace(/\W/g, "")}.${Date.now()}@example.com`;
  await page.getByRole("button", { name: accounts.accounts.new }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("textbox", { name: accounts.fields.email }).fill(email);
  await drawer.getByRole("textbox", { name: accounts.fields.first_name }).fill("E2E New");
  await drawer.getByRole("checkbox", { name: accounts.fields.send_link }).uncheck();
  await drawer.getByRole("button", { name: accounts.accounts.create }).click();
  await expect(drawer).toBeHidden();

  await rowAction(page, email, app.tcf_governance.common.edit);
  const detail = page.getByRole("dialog");
  // The multiple select's combobox opens from the keyboard.
  await detail.getByRole("combobox", { name: accounts.fields.roles }).focus();
  await page.keyboard.press("Enter");
  await page.getByRole("option", { name: "Party Manager" }).click();
  await page.keyboard.press("Escape");
  await detail.getByRole("button", { name: accounts.accounts.save_roles }).click();
  await expect(page.getByText(accounts.accounts.roles_saved)).toBeVisible();
});

test("an Integration Manager rotates a key and sees the secret once", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "row actions are cards on phones");
  await signIn(page, "e2e.integrationmanager@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/integration-clients$/);
  await rowAction(page, "E2E ERP", keys.rotate);
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("textbox", { name: keys.reason }).fill("End-to-end run");
  await dialog.getByRole("button", { name: keys.rotate }).click();
  await expect(dialog.getByText(keys.secret).first()).toBeVisible();
  await dialog.getByRole("button", { name: keys.done }).click();
  await expect(dialog).toBeHidden();
  await rowAction(page, "E2E ERP", keys.rotate);
  await expect(page.getByRole("dialog").getByText(keys.rotate_replaces)).toBeVisible();
});

test("a Security Manager tightens a file policy, then resets it", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "row actions are cards on phones");
  await signIn(page, "e2e.securitymanager@example.com", "/governance/file-policies");
  await rowAction(page, "tcf_core.files:*", policies.tighten);
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("spinbutton", { name: policies.fields.max_size }).fill("1");
  await drawer.getByRole("button", { name: policies.tighten, exact: true }).click();
  await expect(drawer).toBeHidden();
  const row = page.getByRole("row").filter({ hasText: "tcf_core.files:*" }).first();
  await expect(row.getByText(policies.tightened, { exact: true })).toBeVisible();
  await rowAction(page, "tcf_core.files:*", policies.tighten);
  await page.getByRole("dialog").getByRole("button", { name: policies.reset }).click();
  await expect(row.getByText(policies.as_declared, { exact: true })).toBeVisible();
});

test("an Auditor reads the integration clients with nothing to change", async ({ page }) => {
  await signIn(page, "e2e.auditor@example.com", "/governance/integration-clients");
  await expect(
    page.getByRole("heading", { level: 1, name: clients.tcf_governance.integration_clients.title }),
  ).toBeVisible();
  await expect(page.getByText("E2E ERP").first()).toBeVisible();
  await expect(
    page.getByRole("button", { name: clients.tcf_governance.integration_clients.new }),
  ).toHaveCount(0);
});

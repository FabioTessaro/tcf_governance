// Governance's privacy, security and records journeys (TST-E2E-002), as the
// accounts of the governance seed (tcf_governance_shared/seed.py) and core's
// employee, who has no governance role: the employee asks for a copy of their
// data on My data and withdraws it (SEC-PRIV-004); the Data Protection
// Officer records a request received by letter and asks the requester to
// prove who they are (SEC-PRIV-004); a Security Manager records an incident
// (SEC-INC-001); a Records Manager places a legal hold on a party and
// releases it (SEC-REC-004).
import { expect, test, type Page } from "@playwright/test";

import requests from "../../../features/data_subject_requests/locales/en.json" with { type: "json" };
import records from "../../../features/records_management/locales/en.json" with { type: "json" };
import incidents from "../../../features/security_incidents/locales/en.json" with { type: "json" };
import app from "../../../locales/en.json" with { type: "json" };

const password = process.env.E2E_PASSWORD ?? "Tolerance-Lathe-42-Granite"; // gitleaks:allow (synthetic, test sites only)
const dsr = requests.tcf_governance.data_subject_requests;
const rec = records.tcf_governance.records_management;
const inc = incidents.tcf_governance.security_incidents;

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

const unique = (prefix: string) =>
  `${prefix} ${test.info().project.name.replace(/\W/g, "")} ${Date.now()}`;

/** Withdraw every open request of the signed-in person, so each run starts the same. */
async function withdrawAll(page: Page): Promise<void> {
  const withdraw = page.getByRole("main").getByRole("button", { name: dsr.my_data.withdraw });
  while (await withdraw.count()) {
    const before = await withdraw.count();
    await withdraw.first().click();
    await page.getByRole("alertdialog").getByRole("button", { name: dsr.my_data.withdraw }).click();
    await expect(withdraw).toHaveCount(before - 1);
  }
}

test("anyone signed in asks for a copy of their data, then withdraws it", async ({
  page,
}, info) => {
  // One person's open requests: the projects would race on the same account.
  test.skip(info.project.name.endsWith("-mobile"), "the same account as on desktop");
  await signIn(page, "e2e.employee@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/my-data$/);
  // The person's requests have loaded: some, or none yet.
  const main = page.getByRole("main");
  await expect(
    main.getByRole("listitem").or(main.getByText(dsr.my_data.empty)).first(),
  ).toBeVisible();
  await withdrawAll(page);
  await page.getByRole("button", { name: dsr.my_data.new }).click();
  await page.getByRole("textbox", { name: dsr.my_data.details }).fill(unique("E2E copy"));
  await page.getByRole("button", { name: dsr.my_data.send }).click();
  await expect(page.getByText(dsr.my_data.sent).first()).toBeVisible();
  await withdrawAll(page);
  await expect(page.getByText(dsr.my_data.withdrawn).first()).toBeVisible();
});

test("the officer records a request by letter and asks who is asking", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "the drawer form is checked on desktop");
  await signIn(page, "e2e.dpo@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/privacy\/requests$/);
  const requester = unique("E2E Letter");
  await page.getByRole("button", { name: dsr.new }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("radio", { name: dsr.kinds.none }).click();
  await drawer
    .getByRole("textbox", { name: dsr.fields.requester_name, exact: true })
    .fill(requester);
  await drawer.getByRole("button", { name: dsr.record }).click();
  await expect(page).toHaveURL(/\/portal\/governance\/privacy\/requests\/DSR-\d+$/);
  await expect(page.getByText(requester).first()).toBeVisible();
  await page.getByRole("button", { name: dsr.actions.ask_requester.button }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("textbox", { name: dsr.fields.note }).fill("Please send a signed copy");
  await dialog.getByRole("button", { name: dsr.actions.ask_requester.confirm }).click();
  await expect(page.getByText(dsr.actions.ask_requester.done).first()).toBeVisible();
  await expect(page.getByText(dsr.statuses["Awaiting requester"]).first()).toBeVisible();
});

test("a Security Manager records an incident", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "the drawer form is checked on desktop");
  await signIn(page, "e2e.securitymanager@example.com", "/governance/incidents");
  const title = unique("E2E Phishing");
  await page.getByRole("button", { name: inc.new }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("textbox", { name: inc.fields.title }).fill(title);
  await drawer.getByRole("button", { name: app.tcf_governance.common.save }).click();
  await expect(drawer).toBeHidden();
  await expect(page.getByText(title).first()).toBeVisible();
});

test("a Records Manager places a legal hold on a party and releases it", async ({ page }, info) => {
  test.skip(info.project.name.endsWith("-mobile"), "row actions are cards on phones");
  await signIn(page, "e2e.recordsmanager@example.com", "/governance");
  await expect(page).toHaveURL(/\/portal\/governance\/records\/retention-classes$/);
  await page.goto("/portal/governance/records/legal-holds");
  const title = unique("E2E Dispute");
  await page.getByRole("button", { name: rec.holds.new }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByRole("textbox", { name: rec.fields.title }).fill(title);
  await drawer.getByRole("radio", { name: rec.scopes.Party }).click();
  await drawer.getByRole("combobox", { name: rec.fields.party }).fill("E2E Held");
  await page
    .getByRole("option", { name: /E2E Held Supplier/ })
    .first()
    .click();
  await drawer.getByRole("textbox", { name: rec.fields.reason }).fill("Supplier dispute");
  await drawer.getByRole("button", { name: app.tcf_governance.common.save }).click();
  await expect(drawer).toBeHidden();
  await rowAction(page, title, rec.holds.release);
  await page.getByRole("alertdialog").getByRole("button", { name: rec.holds.release }).click();
  await expect(page.getByText(rec.holds.released.replace("{name}", title)).first()).toBeVisible();
});

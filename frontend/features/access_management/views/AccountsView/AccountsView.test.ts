import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import AccountForm from "../../components/AccountForm/AccountForm.vue";
import en from "../../locales/en.json";

import AccountsView from "./AccountsView.vue";

const texts = en.tcf_governance.access_management;
const BASE = "/api/method/tcf_governance.access_management.api";

const state = vi.hoisted(() => ({ roles: ["Access Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Access Manager"];
});

const bob = {
  user: "bob@example.com",
  full_name: "Bob Stone",
  user_type: "System User",
  enabled: true,
  roles: ["Desk User", "Party Manager", "Accounts User"],
  parties: [],
  service_account: false,
  last_login: "2026-12-01 09:00:00",
  last_active: null,
  manageable: true,
};

function serve() {
  const calls = { roles: vi.fn(), created: vi.fn() };
  server.use(
    http.get(`${BASE}.accounts`, () => answer({ items: [bob], total: 1, page: 1 })),
    http.get(`${BASE}.assignable`, () => answer({ roles: ["Party Manager", "Auditor"] })),
    http.post(`${BASE}.set_roles`, async ({ request }) => {
      const body = (await request.json()) as { roles: string[] };
      calls.roles(body);
      return answer({ ...bob, roles: ["Desk User", "Accounts User", ...body.roles] });
    }),
    http.post(`${BASE}.create_account`, async ({ request }) => {
      calls.created(await request.json());
      return failure("core.validation_failed", 422, [{ field: "email", code: "core.invalid" }]);
    }),
  );
  return calls;
}

async function mount() {
  const wrapper = render(AccountsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Bob Stone"));
  return wrapper;
}

describe("AccountsView (SEC-BASE-010)", () => {
  it("lists accounts with their type and roles", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.types.internal);
    expect(wrapper.text()).toContain("Party Manager");
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("changes only the assignable roles, and shows the others as they are", async () => {
    const calls = serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label='Edit']").trigger("click");
    await flushPromises();
    const drawer = document.body.querySelector("[role='dialog']");
    expect(drawer?.textContent).toContain(texts.other_roles);
    expect(drawer?.textContent).toContain("Accounts User");
    const save = [...(drawer?.querySelectorAll("button") ?? [])].find(
      (b) => b.textContent?.trim() === texts.accounts.save_roles,
    );
    save?.click();
    await vi.waitFor(() =>
      expect(calls.roles).toHaveBeenCalledWith({ user: bob.user, roles: ["Party Manager"] }),
    );
  });

  it("opens an account it may not change read-only", async () => {
    serve();
    server.use(
      http.get(`${BASE}.accounts`, () =>
        answer({ items: [{ ...bob, manageable: false }], total: 1, page: 1 }),
      ),
    );
    const wrapper = await mount();
    await wrapper.get("button[aria-label='View']").trigger("click");
    await flushPromises();
    const drawer = document.body.querySelector("[role='dialog']");
    expect(drawer?.textContent).toContain(texts.accounts.not_manageable);
    expect(drawer?.textContent).not.toContain(texts.accounts.save_roles);
  });

  it("creates an internal account and shows the server's field errors", async () => {
    const calls = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.accounts.new)
      ?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(AccountForm);
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(calls.created).toHaveBeenCalledWith(expect.objectContaining({ send_link: true }));
    expect(form.find("[aria-invalid='true']").exists()).toBe(true);
  });

  it("gives an Auditor the review but nothing to change", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.accounts.new)).toBeUndefined();
    expect(wrapper.findAll("button").some((b) => b.text() === texts.accounts.export)).toBe(true);
    expect(wrapper.find("button[aria-label='Edit']").exists()).toBe(false);
  });
});

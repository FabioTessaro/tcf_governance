import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import AuthorisationForm from "../../components/AuthorisationForm/AuthorisationForm.vue";
import en from "../../locales/en.json";

import AuthorisationsView from "./AuthorisationsView.vue";

const texts = en.tcf_governance.classification_levels;
const BASE = "/api/method/tcf_governance.classification_levels.api";

const state = vi.hoisted(() => ({ roles: ["Security Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Security Manager"];
});

const grant = {
  name: "CA-0001",
  user: "bob@example.com",
  full_name: "Bob Stone",
  classification_level: "secret",
  reason: "Runs the audit",
  valid_from: "2026-12-01",
  valid_to: null,
  granted_by: "ada@example.com",
  active: true,
};

function serve() {
  const revoked = vi.fn();
  server.use(
    http.get(`${BASE}.authorisations`, () => answer({ items: [grant], total: 1, page: 1 })),
    http.post(`${BASE}.revoke`, async ({ request }) => {
      revoked(await request.json());
      return answer(null);
    }),
    http.get(`${BASE}.levels`, () =>
      answer({
        items: [
          {
            code: "secret",
            label: "Secret",
            rank: 30,
            requires_authorisation: true,
            audit_reads: true,
            restricted_search: true,
            allowed_storage_classes: [],
          },
          {
            code: "public",
            label: "Public",
            rank: 0,
            requires_authorisation: false,
            audit_reads: false,
            restricted_search: false,
            allowed_storage_classes: [],
          },
        ],
        total: 2,
        page: 1,
      }),
    ),
    http.get(`${BASE}.users`, () =>
      answer({ items: [{ user: "bob@example.com", full_name: "Bob Stone" }] }),
    ),
  );
  return { revoked };
}

async function mount() {
  const wrapper = render(AuthorisationsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Bob Stone"));
  return wrapper;
}

describe("AuthorisationsView (DOM-CLS-003)", () => {
  it("lists who holds which level, and whether it runs", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain("secret");
    expect(wrapper.text()).toContain(en.tcf_governance.classification_levels.authorisations.title);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("revokes an authorisation only after confirmation", async () => {
    const { revoked } = serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label^='More actions']").trigger("click");
    await flushPromises();
    const item = [...document.body.querySelectorAll<HTMLElement>("[role='menuitem']")].find((el) =>
      el.textContent?.includes(texts.authorisations.revoke),
    );
    item?.click();
    await flushPromises();
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(dialog?.textContent).toContain("Bob Stone");
    expect(revoked).not.toHaveBeenCalled();
    const confirm = [...(dialog?.querySelectorAll("button") ?? [])].find(
      (b) => b.textContent?.trim() === texts.authorisations.revoke,
    );
    confirm?.click();
    await vi.waitFor(() => expect(revoked).toHaveBeenCalledWith({ name: "CA-0001" }));
  });

  it("gives an Auditor nothing to grant or revoke", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.find("button[aria-label^='More actions']").exists()).toBe(false);
    expect(
      wrapper.findAll("button").find((b) => b.text() === texts.authorisations.new),
    ).toBeUndefined();
  });

  it("offers only the levels that need an authorisation, and shows the server's field errors", async () => {
    serve();
    server.use(
      http.post(`${BASE}.grant`, () =>
        failure("core.validation_failed", 422, [{ field: "reason", code: "core.required" }]),
      ),
    );
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.authorisations.new)
      ?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(AuthorisationForm);
    const levels = form.findAllComponents({ name: "Select" })[1];
    expect((levels?.props("options") as { value: string }[]).map((o) => o.value)).toEqual([
      "secret",
    ]);
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(form.find("[aria-invalid='true']").exists()).toBe(true);
  });
});

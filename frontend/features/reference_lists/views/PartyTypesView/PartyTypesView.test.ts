import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import PartyTypeForm from "../../components/PartyTypeForm/PartyTypeForm.vue";
import en from "../../locales/en.json";

import PartyTypesView from "./PartyTypesView.vue";

const texts = en.tcf_governance.reference_lists;
const BASE = "/api/method/tcf_governance.reference_lists.api";

const state = vi.hoisted(() => ({ roles: ["Party Manager"] }));
vi.mock("@shared/frappe", async (original) => {
  const actual = await original<typeof import("@shared/frappe")>();
  return {
    ...actual,
    boot: {
      ...actual.boot,
      get session() {
        return {
          user: "ada@example.com",
          full_name: "Ada",
          roles: state.roles,
          user_type: "System User",
        };
      },
    },
  };
});

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Party Manager"];
});

const customer = { code: "customer", label: "Customer", profile_doctype: null, is_active: true };

function serve() {
  const lists = vi.fn();
  const created = vi.fn();
  server.use(
    http.get(`${BASE}.party_types`, () => {
      lists();
      return answer({ items: [customer], total: 1, page: 1 });
    }),
    http.post(`${BASE}.create_party_type`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      created(body);
      return answer({ ...customer, ...body });
    }),
  );
  return { lists, created };
}

async function mount() {
  const wrapper = render(PartyTypesView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Customer"));
  return wrapper;
}

const button = (wrapper: Awaited<ReturnType<typeof mount>>, label: string) =>
  wrapper.findAll("button").find((b) => b.text() === label);

async function fillNew(wrapper: Awaited<ReturnType<typeof mount>>) {
  await button(wrapper, texts.party_types.new)?.trigger("click");
  await flushPromises();
  const form = wrapper.getComponent(PartyTypeForm);
  const [code, label] = form.findAll("input[type='text'], input:not([type])");
  await code?.setValue("supplier");
  await label?.setValue("Supplier");
  await form.get("form").trigger("submit");
  await flushPromises();
  return form;
}

describe("PartyTypesView (DOM-PTY-011)", () => {
  it("lists the party types", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.get("h1").text()).toBe(texts.party_types.title);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("lets a Party Manager add a type, then reloads the list", async () => {
    const { lists, created } = serve();
    const wrapper = await mount();
    await fillNew(wrapper);
    expect(created).toHaveBeenCalledWith(
      expect.objectContaining({ code: "supplier", label: "Supplier", is_active: true }),
    );
    await vi.waitFor(() => expect(lists).toHaveBeenCalledTimes(2));
  });

  it("words a taken code for this form (core.conflict)", async () => {
    serve();
    server.use(http.post(`${BASE}.create_party_type`, () => failure("core.conflict", 409)));
    const wrapper = await mount();
    const form = await fillNew(wrapper);
    expect(form.text()).toContain(texts.code_taken);
  });

  it("shows a server field error next to its field", async () => {
    serve();
    server.use(
      http.post(`${BASE}.create_party_type`, () =>
        failure("core.validation_failed", 422, [{ field: "label", code: "core.required" }]),
      ),
    );
    const wrapper = await mount();
    const form = await fillNew(wrapper);
    expect(form.find("[aria-invalid='true']").exists()).toBe(true);
  });

  it("opens a type read-only for an Auditor, with nothing to add or save", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(button(wrapper, texts.party_types.new)).toBeUndefined();
    await wrapper.get("button[aria-label='View']").trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(PartyTypeForm);
    expect(form.findAll("button[type='submit']")).toHaveLength(0);
  });
});

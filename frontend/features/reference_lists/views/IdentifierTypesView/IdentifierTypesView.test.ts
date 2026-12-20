import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import IdentifierTypeForm from "../../components/IdentifierTypeForm/IdentifierTypeForm.vue";
import en from "../../locales/en.json";

import IdentifierTypesView from "./IdentifierTypesView.vue";

const texts = en.tcf_governance.reference_lists;
const BASE = "/api/method/tcf_governance.reference_lists.api";

const state = vi.hoisted(() => ({ roles: ["System Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
});

const vat = { code: "vat", label: "VAT number", validation_pattern: "^IT\\d{11}$" };

describe("IdentifierTypesView (DOM-PTY-011)", () => {
  it("lists the identifier types with their pattern", async () => {
    server.use(
      http.get(`${BASE}.identifier_types`, () => answer({ items: [vat], total: 1, page: 1 })),
    );
    const wrapper = render(IdentifierTypesView, {}, messages);
    await vi.waitFor(() => expect(wrapper.text()).toContain("^IT"));
    expect(wrapper.text()).toContain("^IT\\d{11}$");
    expect(wrapper.get("h1").text()).toBe(texts.identifier_types.title);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("edits a type without changing its code", async () => {
    const updated = vi.fn();
    server.use(
      http.get(`${BASE}.identifier_types`, () => answer({ items: [vat], total: 1, page: 1 })),
      http.post(`${BASE}.update_identifier_type`, async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        updated(body);
        return answer({ ...vat, ...body });
      }),
    );
    const wrapper = render(IdentifierTypesView, {}, messages);
    await vi.waitFor(() => expect(wrapper.text()).toContain("^IT"));
    await wrapper.get("button[aria-label='Edit']").trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(IdentifierTypeForm);
    const code = form.get("input");
    expect(code.attributes("readonly")).toBeDefined();
    await form.findAll("input")[1]?.setValue("VAT no.");
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(updated).toHaveBeenCalledWith(
      expect.objectContaining({ code: "vat", label: "VAT no." }),
    );
  });
});

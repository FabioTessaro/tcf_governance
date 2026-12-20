import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import TighteningForm from "../../components/TighteningForm/TighteningForm.vue";
import en from "../../locales/en.json";

import FilePoliciesView from "./FilePoliciesView.vue";

const texts = en.tcf_governance.file_controls;
const BASE = "/api/method/tcf_governance.file_controls.api";
const MiB = 1024 * 1024;

const state = vi.hoisted(() => ({ roles: ["Security Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Security Manager"];
});

const values = {
  max_size: 25 * MiB,
  antivirus: "async",
  allowed_types: ["application/pdf", "image/png"],
  storage_class: "standard",
  retention_class: "default",
};
const policy = {
  id: "tcf_core.files:*",
  app: "tcf_core",
  feature: null,
  doctype: null,
  field: null,
  declared: values,
  effective: values,
  tightened: false,
};

function serve() {
  const tightened = vi.fn();
  server.use(
    http.get(`${BASE}.policies`, () => answer({ items: [policy] })),
    http.post(`${BASE}.tighten`, async ({ request }) => {
      tightened(await request.json());
      return failure("core.files.policy_loosened", 422);
    }),
  );
  return tightened;
}

async function mount() {
  const wrapper = render(FilePoliciesView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("tcf_core.files:*"));
  return wrapper;
}

describe("FilePoliciesView (BE-FILE-006)", () => {
  it("lists the policies as they apply", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain("25 MiB");
    expect(wrapper.text()).toContain(texts.antivirus.async);
    expect(wrapper.text()).toContain(texts.as_declared);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("sends a tightening in bytes and shows the server's refusal", async () => {
    const tightened = serve();
    const wrapper = await mount();
    await wrapper.get(`button[aria-label='${texts.tighten}']`).trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(TighteningForm);
    await form.get("form").trigger("submit");
    await vi.waitFor(() =>
      expect(tightened).toHaveBeenCalledWith({
        policy: "tcf_core.files:*",
        max_size: null,
        antivirus: null,
        allowed_types: null,
      }),
    );
    await flushPromises();
    expect(form.text()).toContain("not loosen it");
  });

  it("shows an Auditor the declared values without a form", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label='View']").trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(TighteningForm);
    expect(form.text()).toContain(texts.declared.max_size);
    expect(form.find("form").exists()).toBe(false);
  });
});

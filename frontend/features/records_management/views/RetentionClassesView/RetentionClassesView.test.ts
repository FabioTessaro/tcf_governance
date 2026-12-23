import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import RetentionClassForm from "../../components/RetentionClassForm/RetentionClassForm.vue";
import en from "../../locales/en.json";

import RetentionClassesView from "./RetentionClassesView.vue";

const texts = en.tcf_governance.records_management;
const BASE = "/api/method/tcf_governance.records_management.api";

const state = vi.hoisted(() => ({ roles: ["Records Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Records Manager"];
});

const used = {
  code: "security-incident",
  label: "Security incidents",
  description: null,
  retention_period: 5,
  period_unit: "years",
  trigger: "closure",
  disposition: "review",
  classification: null,
  used_by: ["Security Incident"],
  can_delete: false,
};
const unused = { ...used, code: "spare", label: "Spare", used_by: [], can_delete: true };

function serve() {
  const saved = vi.fn();
  const deleted = vi.fn();
  server.use(
    http.get(`${BASE}.retention_classes`, () =>
      answer({ items: [used, unused], total: 2, page: 1 }),
    ),
    http.post(`${BASE}.save_retention_class`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      saved(body);
      return answer({ ...used, ...body, used_by: [], can_delete: true });
    }),
    http.post(`${BASE}.delete_retention_class`, async ({ request }) => {
      deleted(await request.json());
      return answer({ items: [used], total: 1, page: 1 });
    }),
  );
  return { saved, deleted };
}

async function mount() {
  const wrapper = render(RetentionClassesView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Security incidents"));
  return wrapper;
}

async function newClass(wrapper: Awaited<ReturnType<typeof mount>>) {
  await wrapper
    .findAll("button")
    .find((b) => b.text() === texts.classes.new)
    ?.trigger("click");
  await flushPromises();
  const form = wrapper.getComponent(RetentionClassForm);
  const [code, label] = form.findAll("input[autocomplete='off']");
  await code?.setValue("contracts");
  await label?.setValue("Contracts");
  await form.get("form").trigger("submit");
  await flushPromises();
  return form;
}

describe("RetentionClassesView (SEC-REC-001)", () => {
  it("lists the classes with how long they keep records", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain("5 years");
    expect(wrapper.text()).toContain(texts.triggers.closure);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("lets a Records Manager add a class", async () => {
    const { saved } = serve();
    const wrapper = await mount();
    await newClass(wrapper);
    expect(saved).toHaveBeenCalledWith(
      expect.objectContaining({
        new: true,
        code: "contracts",
        label: "Contracts",
        retention_period: 10,
        period_unit: "years",
      }),
    );
  });

  it("words a taken code for this form", async () => {
    serve();
    server.use(http.post(`${BASE}.save_retention_class`, () => failure("core.conflict", 409)));
    const wrapper = await mount();
    const form = await newClass(wrapper);
    expect(form.text()).toContain(texts.code_taken);
  });

  it("deletes only an unused class, after confirmation", async () => {
    const { deleted } = serve();
    const wrapper = await mount();
    const deletes = wrapper.findAll(`button[aria-label='${texts.classes.delete}']`);
    expect(deletes).toHaveLength(1);
    await deletes[0]?.trigger("click");
    await flushPromises();
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(dialog?.textContent).toContain("Spare");
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.classes.delete)
      ?.click();
    await vi.waitFor(() => expect(deleted).toHaveBeenCalledWith({ code: "spare" }));
  });

  it("opens a class read-only for an Auditor", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.classes.new)).toBeUndefined();
    await wrapper.findAll("button[aria-label='View']")[0]?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(RetentionClassForm);
    expect(form.findAll("button[type='submit']")).toHaveLength(0);
    expect(form.text()).toContain("Security Incident");
  });
});

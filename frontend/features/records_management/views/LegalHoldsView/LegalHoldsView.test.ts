import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import LegalHoldForm from "../../components/LegalHoldForm/LegalHoldForm.vue";
import en from "../../locales/en.json";

import LegalHoldsView from "./LegalHoldsView.vue";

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

const hold = {
  name: "LH-00001",
  title: "Supplier dispute",
  status: "Active",
  hold_owner: "ada@example.com",
  scope_type: "Party",
  reference_doctype: null,
  reference_name: null,
  party: "P-0001",
  party_name: "Acme Ltd",
  from_date: null,
  to_date: null,
  reason: "Litigation",
  released_on: null,
  released_by: null,
};

function serve() {
  const saved = vi.fn();
  const released = vi.fn();
  server.use(
    http.get(`${BASE}.legal_holds`, () => answer({ items: [hold], total: 1, page: 1 })),
    http.get(`${BASE}.hold_doctypes`, () =>
      answer({ items: [{ value: "Security Incident", app: "tcf_core" }] }),
    ),
    http.get(`${BASE}.hold_parties`, () =>
      answer({ items: [{ value: "P-0001", label: "Acme Ltd" }] }),
    ),
    http.post(`${BASE}.save_legal_hold`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      saved(body);
      return answer({ ...hold, ...body, name: body.name ?? "LH-00002" });
    }),
    http.post(`${BASE}.release_legal_hold`, async ({ request }) => {
      released(await request.json());
      return answer({ ...hold, status: "Released" });
    }),
  );
  return { saved, released };
}

async function mount() {
  const wrapper = render(LegalHoldsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Supplier dispute"));
  return wrapper;
}

describe("LegalHoldsView (SEC-REC-004)", () => {
  it("lists the holds with what they cover", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain("Acme Ltd");
    expect(wrapper.text()).toContain(texts.open_ended);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("edits a hold on a party, keeping its owner", async () => {
    const { saved } = serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label='Edit']").trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(LegalHoldForm);
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(saved).toHaveBeenCalledWith(
      expect.objectContaining({
        name: "LH-00001",
        scope_type: "Party",
        party: "P-0001",
        reference_doctype: null,
        hold_owner: "ada@example.com",
      }),
    );
  });

  it("places a hold on one record", async () => {
    const { saved } = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.holds.new)
      ?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(LegalHoldForm);
    const [title, record] = form.findAll("input[autocomplete='off']");
    await title?.setValue("Audit 2026");
    await record?.setValue("SI-00001");
    await form.get("textarea").setValue("External audit");
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(saved).toHaveBeenCalledWith(
      expect.objectContaining({
        name: null,
        title: "Audit 2026",
        scope_type: "Record",
        reference_name: "SI-00001",
        party: null,
        reason: "External audit",
      }),
    );
  });

  it("releases a hold only after confirmation", async () => {
    const { released } = serve();
    const wrapper = await mount();
    await wrapper.get(`button[aria-label='${texts.holds.release}']`).trigger("click");
    await flushPromises();
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(released).not.toHaveBeenCalled();
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.holds.release)
      ?.click();
    await vi.waitFor(() => expect(released).toHaveBeenCalledWith({ name: "LH-00001" }));
  });

  it("gives an Auditor nothing to place or release", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.holds.new)).toBeUndefined();
    expect(wrapper.findAll(`button[aria-label='${texts.holds.release}']`)).toHaveLength(0);
  });
});

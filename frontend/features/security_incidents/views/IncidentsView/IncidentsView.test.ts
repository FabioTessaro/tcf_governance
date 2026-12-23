import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import type { IncidentOut } from "../../api/security_incidents.api.types";
import IncidentForm from "../../components/IncidentForm/IncidentForm.vue";
import en from "../../locales/en.json";

import IncidentsView from "./IncidentsView.vue";

const texts = en.tcf_governance.security_incidents;
const BASE = "/api/method/tcf_governance.security_incidents.api";

const state = vi.hoisted(() => ({ roles: ["Security Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Security Manager"];
});

const row = {
  name: "SI-00001",
  title: "Leaked laptop",
  status: "Open",
  severity: "High",
  detected_at: "2026-12-18T08:00:00",
  source: "manual",
  personal_data_involved: true,
  next_due: "2026-12-21T08:00:00",
  overdue: true,
};
const incident: IncidentOut = {
  ...row,
  breach_tasks_created: true,
  actively_exploited_vulnerability: false,
  milestones: [{ key: "breach_notification_due", due: "2026-12-21T08:00:00", overdue: true }],
  can_edit: true,
};

function serve() {
  const saved = vi.fn();
  server.use(
    http.get(`${BASE}.incidents`, () => answer({ items: [row], total: 1, page: 1 })),
    http.get(`${BASE}.incident`, () => answer(incident)),
    http.post(`${BASE}.save_incident`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      saved(body);
      return answer({ ...incident, ...body, name: body.name ?? "SI-00002" });
    }),
  );
  return { saved };
}

async function mount() {
  const wrapper = render(IncidentsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Leaked laptop"));
  return wrapper;
}

describe("IncidentsView (SEC-INC-001…004)", () => {
  it("lists the incidents with their next deadline, the overdue ones marked", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.statuses.Open);
    expect(wrapper.text()).toContain(texts.severities.High);
    expect(wrapper.text()).toContain("overdue");
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("opens an incident with its reporting deadlines and saves it", async () => {
    const { saved } = serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label='Edit']").trigger("click");
    await vi.waitFor(() => expect(wrapper.findComponent(IncidentForm).exists()).toBe(true));
    const form = wrapper.getComponent(IncidentForm);
    expect(form.text()).toContain(texts.milestone.breach_notification_due);
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(saved).toHaveBeenCalledWith(
      expect.objectContaining({
        name: "SI-00001",
        title: "Leaked laptop",
        personal_data_involved: true,
        authority_notified_on: null,
      }),
    );
  });

  it("records a new incident", async () => {
    const { saved } = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.new)
      ?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(IncidentForm);
    await form.get("input[autocomplete='off']").setValue("Phishing");
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(saved).toHaveBeenCalledWith(
      expect.objectContaining({ name: null, title: "Phishing", status: "Open" }),
    );
  });

  it("opens an incident read-only for an Auditor", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.new)).toBeUndefined();
    await wrapper.get("button[aria-label='View']").trigger("click");
    await vi.waitFor(() => expect(wrapper.findComponent(IncidentForm).exists()).toBe(true));
    expect(wrapper.getComponent(IncidentForm).findAll("button[type='submit']")).toHaveLength(0);
  });
});

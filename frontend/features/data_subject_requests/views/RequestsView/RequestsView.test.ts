import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import RequestForm from "../../components/RequestForm/RequestForm.vue";
import en from "../../locales/en.json";

import RequestsView from "./RequestsView.vue";

const texts = en.tcf_governance.data_subject_requests;
const BASE = "/api/method/tcf_governance.data_subject_requests.api";

const state = vi.hoisted(() => ({ roles: ["Data Protection Officer"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);
const push = vi.fn();
vi.mock("vue-router", async (original) => ({
  ...(await original<typeof import("vue-router")>()),
  useRouter: () => ({ push }),
}));

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Data Protection Officer"];
  push.mockReset();
});

const row = {
  name: "DSR-00001",
  request_type: "Erasure",
  status: "Awaiting requester",
  received_on: "2026-11-02T09:00:00",
  due_on: "2026-12-02",
  overdue: true,
  extended: false,
  subject_kind: "user",
  requester_name: "Bob Stone",
  handler: "ada@example.com",
};

function serve() {
  const created = vi.fn();
  server.use(
    http.get(`${BASE}.requests`, () => answer({ items: [row], total: 1, page: 1 })),
    http.get(`${BASE}.subjects`, () =>
      answer({ items: [{ value: "bob@example.com", label: "Bob Stone" }] }),
    ),
    http.post(`${BASE}.create_request`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      created(body);
      return answer({ ...row, name: "DSR-00002", ...body, records: [], files: [], events: [] });
    }),
  );
  return { created };
}

async function mount() {
  const wrapper = render(RequestsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Bob Stone"));
  return wrapper;
}

describe("RequestsView (SEC-PRIV-004)", () => {
  it("lists the requests with their status and the overdue ones marked", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.statuses["Awaiting requester"]);
    expect(wrapper.text()).toContain(texts.types.Erasure);
    expect(wrapper.text()).toContain(texts.overdue);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("opens a request from its row", async () => {
    serve();
    const wrapper = await mount();
    await wrapper.get("button[aria-label='View']").trigger("click");
    expect(push).toHaveBeenCalledWith({
      name: "governance-privacy-request",
      params: { name: "DSR-00001" },
    });
  });

  it("lets the officer record a request received by letter, then opens it", async () => {
    const { created } = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.new)
      ?.trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(RequestForm);
    const label = form
      .findAll("label")
      .find(
        (l) => l.text().startsWith(texts.fields.requester_name) && !l.text().includes("e-mail"),
      );
    await form.get(`#${label?.attributes("for")}`).setValue("Bob Stone");
    await form.get("form").trigger("submit");
    await flushPromises();
    expect(created).toHaveBeenCalledWith(
      expect.objectContaining({
        request_type: "Access",
        channel: "Email",
        subject_kind: "user",
        requester_name: "Bob Stone",
        on_behalf: false,
      }),
    );
    expect(push).toHaveBeenCalledWith({
      name: "governance-privacy-request",
      params: { name: "DSR-00002" },
    });
  });

  it("gives an Auditor nothing to record", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.new)).toBeUndefined();
  });
});

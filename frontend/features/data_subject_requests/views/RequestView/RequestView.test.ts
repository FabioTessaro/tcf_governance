import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import type { RequestOut } from "../../api/data_subject_requests.api.types";
import en from "../../locales/en.json";

import RequestView from "./RequestView.vue";

const texts = en.tcf_governance.data_subject_requests;
const BASE = "/api/method/tcf_governance.data_subject_requests.api";

const state = vi.hoisted(() => ({ roles: ["Data Protection Officer"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);
vi.mock("vue-router", async (original) => ({
  ...(await original<typeof import("vue-router")>()),
  useRouter: () => ({ push: vi.fn() }),
}));

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Data Protection Officer"];
});

const base: RequestOut = {
  name: "DSR-00001",
  request_type: "Erasure",
  status: "In review",
  channel: "Letter",
  received_on: "2026-12-01T09:00:00",
  due_on: "2027-01-01",
  overdue: false,
  days_left: 12,
  paused_days: 0,
  extended: false,
  subject_kind: "user",
  excessive: false,
  restricted: false,
  export_ready: false,
  masked: false,
  user: "bob@example.com",
  requester_name: "Bob Stone",
  requester_email: "bob@example.com",
  on_behalf: false,
  identity_method: "Known contact details",
  identity_verified_on: "2026-12-02T10:00:00",
  records: [
    {
      row: "r1",
      app: "tcf_core",
      ref_doctype: "Party",
      ref_name: "P-0001",
      fields: ["party_name"],
    },
  ],
  files: [{ row: "f1", file: "F-1", file_name: "cv.pdf", erase: false }],
  events: [{ on: "2026-12-01T09:00:00", event: "received", note: "Letter" }],
  actions: ["locate", "execute", "restrict", "extend", "reject", "withdraw"],
};

function serve(value: RequestOut = base) {
  const posted = vi.fn();
  server.use(
    http.get(`${BASE}.request`, () => answer(value)),
    http.post(`${BASE}.:action`, async ({ params, request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      posted(params.action, body);
      return answer({ ...value, status: "In progress", actions: [] });
    }),
  );
  return { posted };
}

async function mount() {
  const wrapper = render(RequestView, { props: { name: "DSR-00001" } }, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("DSR-00001 ·"));
  return wrapper;
}

const button = (wrapper: Awaited<ReturnType<typeof mount>>, label: string) =>
  wrapper.findAll("button").find((b) => b.text() === label);

function dialogButton(label: string): HTMLButtonElement | undefined {
  const dialog = document.body.querySelector("[role='dialog']");
  return [...(dialog?.querySelectorAll("button") ?? [])].find(
    (b) => b.textContent?.trim() === label,
  );
}

describe("RequestView (SEC-PRIV-004)", () => {
  it("shows where the request stands and the steps allowed now", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.statuses["In review"]);
    expect(wrapper.text()).toContain("12");
    expect(wrapper.text()).toContain("Party · P-0001");
    expect(wrapper.text()).toContain(texts.events.received);
    for (const label of [
      texts.actions.locate.button,
      texts.actions.execute.button,
      texts.actions.restrict.button,
      texts.actions.reject.button,
    ])
      expect(button(wrapper, label)).toBeDefined();
    expect(button(wrapper, texts.actions.close.button)).toBeUndefined();
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("searches the records in one click", async () => {
    const { posted } = serve();
    const wrapper = await mount();
    await button(wrapper, texts.actions.locate.button)?.trigger("click");
    await vi.waitFor(() => expect(posted).toHaveBeenCalledWith("locate", { name: "DSR-00001" }));
  });

  it("warns that an erasure cannot be undone before carrying it out", async () => {
    const { posted } = serve();
    const wrapper = await mount();
    await button(wrapper, texts.actions.execute.button)?.trigger("click");
    await flushPromises();
    expect(document.body.textContent).toContain(texts.actions.execute.erasure);
    expect(posted).not.toHaveBeenCalled();
    dialogButton(texts.actions.execute.confirm)?.click();
    await vi.waitFor(() =>
      expect(posted).toHaveBeenCalledWith("execute", { name: "DSR-00001", export_format: null }),
    );
  });

  it("keeps a record from the erasure, with the reason (Art. 17(3))", async () => {
    const { posted } = serve();
    const wrapper = await mount();
    await button(wrapper, texts.exempt)?.trigger("click");
    await flushPromises();
    expect(document.body.textContent).toContain(texts.actions.set_exemption.title);
    dialogButton(texts.actions.set_exemption.confirm)?.click();
    await vi.waitFor(() =>
      expect(posted).toHaveBeenCalledWith(
        "set_exemption",
        expect.objectContaining({ name: "DSR-00001", row: "r1" }),
      ),
    );
  });

  it("shows the server's refusal in the dialog", async () => {
    serve();
    server.use(
      http.post(`${BASE}.reject`, () =>
        failure("core.validation_failed", 422, [{ field: "reason", code: "core.required" }]),
      ),
    );
    const wrapper = await mount();
    await button(wrapper, texts.actions.reject.button)?.trigger("click");
    await flushPromises();
    dialogButton(texts.actions.reject.confirm)?.click();
    await vi.waitFor(() =>
      expect(document.body.querySelector("[role='dialog']")?.textContent).toContain(
        texts.fields.reason,
      ),
    );
    expect(document.body.querySelector("[role='dialog']")).not.toBeNull();
  });

  it("tells an Auditor that who asked is hidden, and offers no steps", async () => {
    state.roles = ["Auditor"];
    serve({
      ...base,
      masked: true,
      requester_name: "Bob Stone",
      requester_email: null,
      user: null,
      actions: [],
    });
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.masked);
    expect(wrapper.text()).not.toContain("Bob Stone");
    expect(button(wrapper, texts.actions.locate.button)).toBeUndefined();
    expect(button(wrapper, texts.exempt)).toBeUndefined();
  });
});

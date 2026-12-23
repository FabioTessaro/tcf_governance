import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import MyDataView from "./MyDataView.vue";

const texts = en.tcf_governance.data_subject_requests;
const BASE = "/api/method/tcf_governance.data_subject_requests.api";

const state = vi.hoisted(() => ({ roles: ["All"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
});

const mine = {
  name: "DSR-00007",
  request_type: "Access",
  status: "In review",
  received_on: "2026-12-01T09:00:00",
  due_on: "2027-01-01",
  response_sent_on: null,
  export_ready: true,
  can_withdraw: true,
};

function serve() {
  const created = vi.fn();
  const withdrawn = vi.fn();
  server.use(
    http.get(`${BASE}.my_requests`, () => answer({ items: [mine] })),
    http.post(`${BASE}.create_my_request`, async ({ request }) => {
      created(await request.json());
      return answer({ ...mine, name: "DSR-00008" });
    }),
    http.post(`${BASE}.withdraw_my_request`, async ({ request }) => {
      withdrawn(await request.json());
      return answer({ items: [{ ...mine, status: "Withdrawn", can_withdraw: false }] });
    }),
  );
  return { created, withdrawn };
}

async function mount() {
  const wrapper = render(MyDataView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("DSR-00007"));
  return wrapper;
}

describe("MyDataView (SEC-PRIV-004, GDPR Art. 12(2))", () => {
  it("lists the person's own requests, with their copy to download", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.statuses["In review"]);
    expect(wrapper.text()).toContain(texts.my_data.download);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("sends a new request, explaining each kind", async () => {
    const { created } = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.my_data.new)
      ?.trigger("click");
    await flushPromises();
    expect(wrapper.text()).toContain(texts.my_data.types.Erasure);
    await wrapper.get("textarea").setValue("All my orders");
    await wrapper.get("form").trigger("submit");
    await vi.waitFor(() =>
      expect(created).toHaveBeenCalledWith({ request_type: "Access", details: "All my orders" }),
    );
  });

  it("withdraws a request only after confirmation", async () => {
    const { withdrawn } = serve();
    const wrapper = await mount();
    await wrapper
      .findAll("button")
      .find((b) => b.text() === texts.my_data.withdraw)
      ?.trigger("click");
    await flushPromises();
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(withdrawn).not.toHaveBeenCalled();
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.my_data.withdraw)
      ?.click();
    await vi.waitFor(() => expect(withdrawn).toHaveBeenCalledWith({ name: "DSR-00007" }));
    await vi.waitFor(() => expect(wrapper.text()).toContain(texts.statuses.Withdrawn));
  });
});

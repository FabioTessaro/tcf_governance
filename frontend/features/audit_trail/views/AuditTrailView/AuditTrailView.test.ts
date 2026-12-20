import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { HttpResponse, http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import AuditTrailView from "./AuditTrailView.vue";

const texts = en.tcf_governance.audit_trail;
const BASE = "/api/method/tcf_governance.audit_trail.api";

const download = vi.fn();
vi.mock("../../../../shared/utils/download", () => ({
  downloadText: (...args: unknown[]) => download(...args),
}));

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  download.mockReset();
});

const event = {
  name: "AE-1",
  timestamp: "2026-12-20 12:04:00",
  event: "user_login",
  category: "access",
  user: "ada@example.com",
  channel: "portal",
  stream: "main",
  seq: 1,
};

function serve(
  check = { checked: true, intact: true, verified_at: "2026-12-20 02:00:00", first_bad_seq: null },
) {
  const exported = vi.fn();
  server.use(
    http.get(`${BASE}.events`, () => answer({ items: [event], total: 1, page: 1 })),
    http.get(`${BASE}.verification`, () => answer(check)),
    http.post(`${BASE}.export`, async ({ request }) => {
      exported(await request.json());
      return answer({ filename: "audit-trail.csv", content: "a,b\n" });
    }),
  );
  return exported;
}

async function mount() {
  const wrapper = render(AuditTrailView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("ada@example.com"));
  await flushPromises();
  return wrapper;
}

describe("AuditTrailView (SEC-AUD-011)", () => {
  it("lists the events and says the chain is intact (SEC-AUD-006)", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.get("h1").text()).toBe(texts.title);
    expect(wrapper.text()).toContain(texts.chain.intact);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("says where a broken chain breaks", async () => {
    serve({
      checked: true,
      intact: false,
      verified_at: "2026-12-20 02:00:00",
      first_bad_seq: 7 as never,
    });
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.chain.broken.replace("{seq}", "7"));
  });

  it("exports what the table shows, as CSV", async () => {
    const exported = serve();
    const wrapper = await mount();
    const button = wrapper.findAll("button").find((b) => b.text() === texts.export);
    await button?.trigger("click");
    await flushPromises();
    expect(exported).toHaveBeenCalledOnce();
    expect(download).toHaveBeenCalledWith("a,b\n", "audit-trail.csv");
  });

  it("says when the export failed", async () => {
    serve();
    server.use(http.post(`${BASE}.export`, () => HttpResponse.json({}, { status: 500 })));
    const wrapper = await mount();
    const button = wrapper.findAll("button").find((b) => b.text() === texts.export);
    await button?.trigger("click");
    await vi.waitFor(() => expect(wrapper.text()).toContain(texts.export_failed));
  });
});

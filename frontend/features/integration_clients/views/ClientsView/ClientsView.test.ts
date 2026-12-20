import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import ClientsView from "./ClientsView.vue";

const texts = en.tcf_governance.integration_clients;
const BASE = "/api/method/tcf_governance.integration_clients.api";

const state = vi.hoisted(() => ({ roles: ["Integration Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Integration Manager"];
});

const erp = {
  client_name: "Acme ERP",
  enabled: true,
  party: "PTY-0001",
  party_name: "Acme",
  service_user: "acme-erp@clients.example.com",
  rate_limit: 300,
  scopes: ["orders:read"],
  description: null,
  has_key: true,
};

function serve() {
  const calls = { rotated: vi.fn(), revoked: vi.fn() };
  server.use(
    http.get(`${BASE}.clients`, () => answer({ items: [erp], total: 1, page: 1 })),
    http.post(`${BASE}.rotate_key`, async ({ request }) => {
      calls.rotated(await request.json());
      return answer({ client: erp.client_name, api_key: "k-123", api_secret: "s-456" });
    }),
    http.post(`${BASE}.revoke_key`, async ({ request }) => {
      calls.revoked(await request.json());
      return answer({ ...erp, has_key: false });
    }),
  );
  return calls;
}

async function mount() {
  const wrapper = render(ClientsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Acme ERP"));
  return wrapper;
}

async function action(wrapper: Awaited<ReturnType<typeof mount>>, label: string) {
  const direct = wrapper.find(`button[aria-label='${label}']`);
  if (direct.exists()) {
    await direct.trigger("click");
  } else {
    await wrapper.get("button[aria-label^='More actions']").trigger("click");
    await flushPromises();
    [...document.body.querySelectorAll<HTMLElement>("[role='menuitem']")]
      .find((el) => el.textContent?.includes(label))
      ?.click();
  }
  await flushPromises();
}

describe("ClientsView (BE-API-011…013)", () => {
  it("lists clients with their party, scopes and key", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain("orders:read");
    expect(wrapper.text()).toContain(texts.keys.has_key);
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("rotates a key and shows the secret once (SEC-OBS-005)", async () => {
    const calls = serve();
    const wrapper = await mount();
    await action(wrapper, texts.keys.rotate);
    const dialog = document.body.querySelector("[role='dialog']");
    expect(dialog?.textContent).toContain(texts.keys.rotate_replaces);
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.keys.rotate)
      ?.click();
    await vi.waitFor(() =>
      expect(calls.rotated).toHaveBeenCalledWith({ client: "Acme ERP", reason: null }),
    );
    await vi.waitFor(() => expect(document.body.textContent).toContain("s-456"));
    expect(document.body.textContent).toContain("k-123");
  });

  it("revokes a key only after confirmation", async () => {
    const calls = serve();
    const wrapper = await mount();
    await action(wrapper, texts.keys.revoke);
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(dialog?.textContent).toContain("Acme ERP");
    expect(calls.revoked).not.toHaveBeenCalled();
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.keys.revoke)
      ?.click();
    await vi.waitFor(() =>
      expect(calls.revoked).toHaveBeenCalledWith({ client: "Acme ERP", reason: null }),
    );
  });

  it("gives an Auditor nothing to change", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.new)).toBeUndefined();
    expect(wrapper.find("button[aria-label^='More actions']").exists()).toBe(false);
    expect(wrapper.find("button[aria-label='View']").exists()).toBe(true);
  });
});

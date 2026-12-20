import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import PlatformSettingsView from "./PlatformSettingsView.vue";

const texts = en.tcf_governance.platform_settings;
const BASE = "/api/method/tcf_governance.platform_settings.api";

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
});

const settings = {
  portal_name: "TCF",
  capability_providers: [],
  rate_limit_default: 600,
  rate_limit_write: 120,
  rate_limit_expensive: 10,
  rate_limit_guest: 30,
  session_minutes_system_users: 480,
  session_minutes_website_users: 120,
  capabilities: [
    { capability: "party_screening", providers: [] },
    { capability: "virus_scanner", providers: ["tcf_clamav"] },
  ],
  can_edit: true,
};

function serve(canEdit = true) {
  const saved = vi.fn();
  server.use(
    http.get(`${BASE}.settings`, () => answer({ ...settings, can_edit: canEdit })),
    http.post(`${BASE}.save`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      saved(body);
      return answer({ ...settings, ...body });
    }),
  );
  return saved;
}

describe("PlatformSettingsView (DOM-SET-001…004)", () => {
  it("saves the settings, with no provider chosen where none is", async () => {
    const saved = serve();
    const wrapper = render(PlatformSettingsView, {}, messages);
    await vi.waitFor(() => expect(wrapper.find("form").exists()).toBe(true));
    expect(wrapper.text()).toContain(texts.no_provider);
    expect(await axe(wrapper.element)).toHaveNoViolations();
    await wrapper.get("form").trigger("submit");
    await vi.waitFor(() =>
      expect(saved).toHaveBeenCalledWith(
        expect.objectContaining({
          portal_name: "TCF",
          capability_providers: [],
          rate_limit_write: 120,
          session_minutes_website_users: 120,
        }),
      ),
    );
  });

  it("offers no save to a reader", async () => {
    serve(false);
    const wrapper = render(PlatformSettingsView, {}, messages);
    await vi.waitFor(() => expect(wrapper.find("form").exists()).toBe(true));
    await flushPromises();
    expect(wrapper.findAll("button").find((b) => b.text() === "Save")).toBeUndefined();
  });
});

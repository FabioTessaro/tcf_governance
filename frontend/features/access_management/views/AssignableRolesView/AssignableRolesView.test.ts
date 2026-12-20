import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import AssignableRolesView from "./AssignableRolesView.vue";

const texts = en.tcf_governance;
const BASE = "/api/method/tcf_governance.access_management.api";

const state = vi.hoisted(() => ({ roles: ["System Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["System Manager"];
});

function serve() {
  const saved = vi.fn();
  server.use(
    http.get(`${BASE}.assignable`, () => answer({ roles: ["Party Manager"] })),
    http.get(`${BASE}.role_options`, () => answer({ roles: ["Auditor", "Party Manager"] })),
    http.post(`${BASE}.save_assignable`, async ({ request }) => {
      const body = (await request.json()) as { roles: string[] };
      saved(body);
      return answer(body);
    }),
  );
  return saved;
}

describe("AssignableRolesView (SEC-BASE-010)", () => {
  it("lets a System Manager save the list", async () => {
    const saved = serve();
    const wrapper = render(AssignableRolesView, {}, messages);
    await flushPromises();
    await vi.waitFor(() => expect(wrapper.find("form").exists()).toBe(true));
    expect(await axe(wrapper.element)).toHaveNoViolations();
    await wrapper.get("form").trigger("submit");
    await vi.waitFor(() => expect(saved).toHaveBeenCalledWith({ roles: ["Party Manager"] }));
  });

  it("shows an Access Manager the list without a form", async () => {
    state.roles = ["Access Manager"];
    serve();
    const wrapper = render(AssignableRolesView, {}, messages);
    await vi.waitFor(() => expect(wrapper.text()).toContain("Party Manager"));
    expect(wrapper.find("form").exists()).toBe(false);
    expect(wrapper.text()).not.toContain(texts.access_management.assignable.helper);
  });
});

import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer, failure } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import LevelForm from "../../components/LevelForm/LevelForm.vue";
import en from "../../locales/en.json";

import LevelsView from "./LevelsView.vue";

const texts = en.tcf_governance.classification_levels;
const BASE = "/api/method/tcf_governance.classification_levels.api";

const state = vi.hoisted(() => ({ roles: ["Security Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Security Manager"];
});

const secret = {
  code: "secret",
  label: "Secret",
  rank: 30,
  audit_reads: true,
  requires_authorisation: true,
  restricted_search: true,
  allowed_storage_classes: ["engineering"],
  default_retention_class: null,
};

function serve() {
  const options = vi.fn();
  const created = vi.fn();
  server.use(
    http.get(`${BASE}.levels`, () => answer({ items: [secret], total: 1, page: 1 })),
    http.get(`${BASE}.level_options`, () => {
      options();
      return answer({
        storage_classes: ["attachments", "engineering"],
        retention_classes: [{ value: "standard", label: "Standard" }],
      });
    }),
    http.post(`${BASE}.create_level`, async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      created(body);
      return answer({ ...secret, ...body });
    }),
  );
  return { options, created };
}

async function mount() {
  const wrapper = render(LevelsView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Secret"));
  return wrapper;
}

async function newLevel(wrapper: Awaited<ReturnType<typeof mount>>) {
  await wrapper
    .findAll("button")
    .find((b) => b.text() === texts.levels.new)
    ?.trigger("click");
  await flushPromises();
  const form = wrapper.getComponent(LevelForm);
  const [code, label] = form.findAll("input[type='text'], input:not([type])");
  await code?.setValue("internal");
  await label?.setValue("Internal");
  await form.get("form").trigger("submit");
  await flushPromises();
  return form;
}

describe("LevelsView (DOM-CLS-006)", () => {
  it("lists the levels with what they demand", async () => {
    serve();
    const wrapper = await mount();
    expect(wrapper.text()).toContain(texts.flags.authorisation);
    expect(wrapper.text()).toContain("engineering");
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("lets a Security Manager add a level, offering the site's storage classes (DOM-CLS-005)", async () => {
    const { options, created } = serve();
    const wrapper = await mount();
    await newLevel(wrapper);
    expect(options).toHaveBeenCalledOnce();
    expect(created).toHaveBeenCalledWith(
      expect.objectContaining({
        code: "internal",
        label: "Internal",
        rank: 0,
        allowed_storage_classes: [],
      }),
    );
  });

  it("words a taken code for this form", async () => {
    serve();
    server.use(http.post(`${BASE}.create_level`, () => failure("core.conflict", 409)));
    const wrapper = await mount();
    const form = await newLevel(wrapper);
    expect(form.text()).toContain(texts.code_taken);
  });

  it("opens a level read-only for an Auditor, without asking for options", async () => {
    state.roles = ["Auditor"];
    const { options } = serve();
    const wrapper = await mount();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.levels.new)).toBeUndefined();
    await wrapper.get("button[aria-label='View']").trigger("click");
    await flushPromises();
    const form = wrapper.getComponent(LevelForm);
    expect(form.findAll("button[type='submit']")).toHaveLength(0);
    expect(options).not.toHaveBeenCalled();
  });
});

import { enableAutoUnmount, flushPromises } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import MemberForm from "../../components/MemberForm/MemberForm.vue";
import en from "../../locales/en.json";

import PartiesView from "./PartiesView.vue";

const texts = en.tcf_governance.party_directory;
const BASE = "/api/method/tcf_governance.party_directory.api";

const state = vi.hoisted(() => ({ roles: ["Party Manager"] }));
vi.mock("@shared/frappe", async (original) =>
  (await import("../../../../tests/utils/session")).mockBoot(original as never, state),
);

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
  state.roles = ["Party Manager"];
});

const acme = {
  name: "PTY-0001",
  party_name: "Acme Steel",
  kind: "Organisation",
  status: "Active",
  parent_party: null,
  classification: "internal",
  roles: [{ party_type: "supplier", valid_from: "2026-01-01", valid_to: null }],
  identifiers: [{ identifier_type: "vat", value: "IT123", valid_from: null, valid_to: null }],
  screening_status: null,
  screening_checked_on: null,
  members: [
    {
      name: "PM-0001",
      user: "eve@acme.example",
      full_name: "Eve Acme",
      member_role: "Buyer",
      is_primary: true,
      valid_from: "2026-01-01",
      valid_to: null,
      active: true,
    },
  ],
};

function serve() {
  const calls = { ended: vi.fn(), added: vi.fn() };
  server.use(
    http.get(`${BASE}.parties`, () =>
      answer({
        items: [
          {
            name: acme.name,
            party_name: acme.party_name,
            kind: acme.kind,
            status: acme.status,
            classification: acme.classification,
            types: ["supplier"],
          },
        ],
        total: 1,
        page: 1,
      }),
    ),
    http.get(`${BASE}.options`, () =>
      answer({
        party_types: [{ value: "supplier", label: "Supplier" }],
        identifier_types: [{ value: "vat", label: "VAT number" }],
        classifications: [{ value: "internal", label: "Internal" }],
      }),
    ),
    http.get(`${BASE}.party`, () => answer(acme)),
    http.get(`${BASE}.external_users`, () => answer({ items: [] })),
    http.post(`${BASE}.end_member`, async ({ request }) => {
      calls.ended(await request.json());
      return answer({ ...acme, members: [{ ...acme.members[0], active: false }] });
    }),
    http.post(`${BASE}.add_member`, async ({ request }) => {
      calls.added(await request.json());
      return answer(acme);
    }),
  );
  return calls;
}

async function open() {
  const wrapper = render(PartiesView, {}, messages);
  await vi.waitFor(() => expect(wrapper.text()).toContain("Acme Steel"));
  return wrapper;
}

async function openParty(wrapper: Awaited<ReturnType<typeof open>>, label: string) {
  await wrapper.get(`button[aria-label='${label}']`).trigger("click");
  await vi.waitFor(() => expect(document.body.textContent).toContain("Eve Acme"));
}

describe("PartiesView (DOM-PTY-001…011)", () => {
  it("lists parties with their types", async () => {
    serve();
    const wrapper = await open();
    expect(wrapper.text()).toContain("supplier");
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("ends a membership only after confirmation (DOM-PTY-003)", async () => {
    const calls = serve();
    const wrapper = await open();
    await openParty(wrapper, "Edit");
    document.body
      .querySelector<HTMLButtonElement>(`button[aria-label='End membership of Eve Acme']`)
      ?.click();
    await flushPromises();
    const dialog = document.body.querySelector("[role='alertdialog']");
    expect(dialog?.textContent).toContain("Acme Steel");
    expect(calls.ended).not.toHaveBeenCalled();
    [...(dialog?.querySelectorAll("button") ?? [])]
      .find((b) => b.textContent?.trim() === texts.members.end)
      ?.click();
    await vi.waitFor(() => expect(calls.ended).toHaveBeenCalledWith({ name: "PM-0001" }));
  });

  it("invites a new external account by email", async () => {
    const calls = serve();
    const wrapper = await open();
    await openParty(wrapper, "Edit");
    [...document.body.querySelectorAll<HTMLButtonElement>("button")]
      .find((b) => b.textContent?.trim() === texts.members.add)
      ?.click();
    await flushPromises();
    const form = wrapper.findComponent(MemberForm);
    [...document.body.querySelectorAll<HTMLButtonElement>("button")]
      .find((b) => b.textContent?.trim() === texts.members.invite)
      ?.click();
    await flushPromises();
    const email = document.body.querySelector<HTMLInputElement>("input[type='email']");
    expect(email).not.toBeNull();
    if (email) {
      email.value = "new@acme.example";
      email.dispatchEvent(new Event("input"));
    }
    await form.get("form").trigger("submit");
    await vi.waitFor(() =>
      expect(calls.added).toHaveBeenCalledWith(
        expect.objectContaining({ party: "PTY-0001", user: null, email: "new@acme.example" }),
      ),
    );
  });

  it("opens a party read-only for an Auditor", async () => {
    state.roles = ["Auditor"];
    serve();
    const wrapper = await open();
    expect(wrapper.findAll("button").find((b) => b.text() === texts.new)).toBeUndefined();
    await openParty(wrapper, "View");
    expect(document.body.textContent).not.toContain(texts.members.add);
    expect(document.body.querySelector("button[aria-label^='End membership']")).toBeNull();
  });
});

import { enableAutoUnmount } from "@vue/test-utils";
import { http } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { axe } from "vitest-axe";

import { server } from "@tests/mocks/server";
import { render } from "@tests/utils/render";

import { answer } from "../../../../tests/utils/api";
import { messages } from "../../../../tests/utils/messages";
import en from "../../locales/en.json";

import QuarantineView from "./QuarantineView.vue";

const texts = en.tcf_governance.file_controls;

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
});

describe("QuarantineView (guide 208 §4)", () => {
  it("lists the files the antivirus holds back, with its finding", async () => {
    server.use(
      http.get("/api/method/tcf_governance.file_controls.api.quarantine", () =>
        answer({
          items: [
            {
              name: "f-1",
              file_name: "invoice.pdf",
              uploaded_by: "eve@acme.example",
              uploaded_on: "2026-12-10T10:00:00",
              size: 2048,
              content_type: "application/pdf",
              scan_status: "infected",
              scan_detail: "Eicar-Test-Signature",
              source: "external",
              storage_class: "standard",
              classification: null,
              attached_to_doctype: "Purchase Order",
              attached_to_name: "PO-1",
            },
          ],
          total: 1,
          page: 1,
        }),
      ),
    );
    const wrapper = render(QuarantineView, {}, messages);
    await vi.waitFor(() => expect(wrapper.text()).toContain("invoice.pdf"));
    expect(wrapper.text()).toContain(texts.scan.infected);
    expect(wrapper.text()).toContain("Eicar-Test-Signature");
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });
});

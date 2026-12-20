import { enableAutoUnmount } from "@vue/test-utils";
import { afterEach, describe, expect, it } from "vitest";
import { axe } from "vitest-axe";

import { render } from "@tests/utils/render";

import { messages } from "../../../../tests/utils/messages";
import type { AuditEventOut } from "../../api/audit_trail.api.types";

import AuditEventDetail from "./AuditEventDetail.vue";

enableAutoUnmount(afterEach);

const event: AuditEventOut = {
  name: "AE-1",
  timestamp: "2026-12-20 12:04:00",
  event: "doc_updated",
  category: "data",
  user: "ada@example.com",
  channel: "portal",
  ref_doctype: "Party",
  ref_name: "P-0001",
  changes: { label: ["Acme", "Acme Ltd"], api_key: ["*****", "*****"] },
  data: { source: "form" },
  stream: "main",
  seq: 42,
};

describe("AuditEventDetail (SEC-AUD-011)", () => {
  it("shows who did what to which record, the changes and the data", async () => {
    const wrapper = render(AuditEventDetail, { props: { event } }, messages);
    expect(wrapper.text()).toContain("ada@example.com");
    expect(wrapper.text()).toContain("Party · P-0001");
    expect(wrapper.text()).toContain("Acme Ltd");
    expect(wrapper.get("pre").text()).toContain('"source": "form"');
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });

  it("shows a secret only as changed, never its value", () => {
    const wrapper = render(AuditEventDetail, { props: { event } }, messages);
    expect(wrapper.find("[data-kind='hidden']").exists()).toBe(true);
    expect(wrapper.text()).not.toContain("*****");
  });

  it("leaves out empty facts and sections", () => {
    const bare = { ...event, ref_doctype: null, ref_name: null, changes: null, data: null };
    const wrapper = render(AuditEventDetail, { props: { event: bare } }, messages);
    expect(wrapper.findAll("h3")).toHaveLength(0);
  });
});

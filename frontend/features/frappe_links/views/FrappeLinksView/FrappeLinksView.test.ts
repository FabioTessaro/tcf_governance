import { enableAutoUnmount } from "@vue/test-utils";
import { afterEach, describe, expect, it } from "vitest";
import { axe } from "vitest-axe";

import { render } from "@tests/utils/render";

import { messages } from "../../../../tests/utils/messages";

import FrappeLinksView from "./FrappeLinksView.vue";

enableAutoUnmount(afterEach);

describe("FrappeLinksView (SYS-ACC-007)", () => {
  it("links the framework's settings in Desk, each in a new tab", async () => {
    const wrapper = render(FrappeLinksView, {}, messages);
    const links = wrapper.findAll("a");
    expect(links.map((a) => a.attributes("href"))).toContain("/app/system-settings");
    for (const link of links) {
      expect(link.attributes("href")).toMatch(/^\/app\//);
      expect(link.attributes("target")).toBe("_blank");
      expect(link.attributes("rel")).toContain("noopener");
    }
    expect(await axe(wrapper.element)).toHaveNoViolations();
  });
});

import { enableAutoUnmount } from "@vue/test-utils";
import { afterEach, describe, expect, it } from "vitest";

import { render } from "@tests/utils/render";

import PageHeader from "./PageHeader.vue";

enableAutoUnmount(afterEach);

describe("PageHeader", () => {
  it("shows the page's title as its heading, the intro and the actions", () => {
    const wrapper = render(PageHeader, {
      props: { title: "Audit trail", intro: "Every event, in order." },
      slots: { actions: "<button>Export</button>" },
    });
    expect(wrapper.get("h1").text()).toBe("Audit trail");
    expect(wrapper.get(".page-header-intro").text()).toBe("Every event, in order.");
    expect(wrapper.get(".page-header-actions button").text()).toBe("Export");
  });

  it("leaves out an intro and actions it does not have", () => {
    const wrapper = render(PageHeader, { props: { title: "Levels" } });
    expect(wrapper.find(".page-header-intro").exists()).toBe(false);
    expect(wrapper.find(".page-header-actions").exists()).toBe(false);
  });
});

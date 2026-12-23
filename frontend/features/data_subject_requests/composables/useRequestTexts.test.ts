import { describe, expect, it } from "vitest";
import { defineComponent } from "vue";

import { render } from "@tests/utils/render";

import { messages } from "../../../tests/utils/messages";

import { useRequestTexts } from "./useRequestTexts";

function texts() {
  let found: ReturnType<typeof useRequestTexts> | undefined;
  render(
    defineComponent({
      setup() {
        found = useRequestTexts();
        return () => null;
      },
    }),
    {},
    messages,
  );
  if (!found) throw new Error("not set up");
  return found;
}

describe("useRequestTexts", () => {
  it("words the server's values, and shows unknown ones as they are", () => {
    const words = texts();
    expect(words.status("Response sent")).toBe("Answered");
    expect(words.event("identity_verified")).toBe("Identity checked");
    expect(words.type("Something new")).toBe("Something new");
    expect(words.channel(null)).toBe("");
  });

  it("gives each status a tone", () => {
    const { statusRules } = texts();
    expect(statusRules.find((rule) => rule.when === "Rejected")?.tone).toBe("danger");
    expect(statusRules.at(-1)?.when).toBe("otherwise");
  });
});

import { afterEach, describe, expect, it, vi } from "vitest";

import { downloadText } from "./download";

afterEach(() => vi.restoreAllMocks());

describe("downloadText", () => {
  it("saves the text under the file name and lets the URL go", () => {
    const create = vi.fn(() => "blob:1");
    const revoke = vi.fn();
    Object.assign(URL, { createObjectURL: create, revokeObjectURL: revoke });
    const click = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(() => undefined);
    downloadText("a,b\n", "audit.csv");
    expect(create).toHaveBeenCalledWith(expect.any(Blob));
    expect(click).toHaveBeenCalledOnce();
    expect((click.mock.contexts[0] as HTMLAnchorElement).download).toBe("audit.csv");
    expect(revoke).toHaveBeenCalledWith("blob:1");
  });
});

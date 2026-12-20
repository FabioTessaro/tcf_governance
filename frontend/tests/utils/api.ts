// Frappe's answers for the MSW handlers of this app's tests (TST-FE-002).
import { HttpResponse } from "msw";

/** A portal API's answer. */
export const answer = (message: unknown) => HttpResponse.json({ message });

/** A portal API's error envelope (BE-API-006). */
export function failure(
  code: string,
  status: number,
  fields: { field: string; code: string }[] = [],
) {
  return HttpResponse.json(
    {
      error: {
        code,
        params: {},
        message: "server text",
        fields: fields.map((field) => ({ ...field, params: {} })),
        trace_id: "t-1",
      },
    },
    { status },
  );
}

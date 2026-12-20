// The file controls page's methods (BE-FILE-006, guide 208 §4): the only code
// of this feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type { Policies, PolicyRow, TighteningIn } from "./file_controls.api.types";

/** The quarantine's list endpoint, for useTableList. */
export const QUARANTINE = "tcf_governance.file_controls.api.quarantine";

const method = (name: string) => `tcf_governance.file_controls.api.${name}`;

/** Every app's file policies, as declared and as tightened. */
export async function policies(): Promise<PolicyRow[]> {
  return (await call<Policies>(method("policies"))).items;
}

/** Tighten a policy; every value empty removes its tightening. */
export async function tighten(data: TighteningIn): Promise<PolicyRow> {
  return call<PolicyRow>(method("tighten"), { ...data }, { write: true });
}

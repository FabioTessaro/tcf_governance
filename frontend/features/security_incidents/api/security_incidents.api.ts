// Security incidents (SEC-INC-001…004): the only code of this feature talking
// to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type { IncidentIn, IncidentOut } from "./security_incidents.api.types";

/** The list endpoint, for useTableList. */
export const INCIDENTS = "tcf_governance.security_incidents.api.incidents";

const method = (name: string) => `tcf_governance.security_incidents.api.${name}`;

export async function loadIncident(name: string): Promise<IncidentOut> {
  return call<IncidentOut>(method("incident"), { name });
}

/** Record a new incident (no name), or change one: only the fields sent change. */
export async function saveIncident(data: IncidentIn): Promise<IncidentOut> {
  return call<IncidentOut>(method("save_incident"), { ...data }, { write: true });
}

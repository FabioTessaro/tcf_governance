// The audit trail's methods (SEC-AUD-011): the only code of this feature
// talking to the backend (FE-STR-008).
import { call, type ListFilter, type ListSort } from "@shared/frappe";

import type { AuditExport, ChainCheck } from "./audit_trail.api.types";

/** The list endpoint, for useTableList. */
export const EVENTS = "tcf_governance.audit_trail.api.events";

/** Every event the filters match, as CSV; the export is itself audited. */
export async function exportEvents(query: {
  sort: ListSort[];
  filters: Record<string, ListFilter>;
}): Promise<AuditExport> {
  return call<AuditExport>("tcf_governance.audit_trail.api.export", { ...query }, { write: true });
}

/** The last daily check of the audit chain (SEC-AUD-006). */
export async function lastCheck(): Promise<ChainCheck> {
  return call<ChainCheck>("tcf_governance.audit_trail.api.verification");
}

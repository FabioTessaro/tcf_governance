// Records management (SEC-REC-001, SEC-REC-004): the only code of this
// feature talking to the backend (FE-STR-008). Retention classes and legal
// holds; disposition is not built yet (SEC-REC-003).
import { call } from "@shared/frappe";

import type {
  DoctypeOptions,
  LegalHoldIn,
  LegalHoldOut,
  PartyOptions,
  RetentionClassIn,
  RetentionClassOut,
} from "./records_management.api.types";

/** The list endpoints, for useTableList. */
export const CLASSES = "tcf_governance.records_management.api.retention_classes";
export const HOLDS = "tcf_governance.records_management.api.legal_holds";

const method = (name: string) => `tcf_governance.records_management.api.${name}`;

export async function saveClass(data: RetentionClassIn): Promise<RetentionClassOut> {
  return call<RetentionClassOut>(method("save_retention_class"), { ...data }, { write: true });
}

export async function deleteClass(code: string): Promise<void> {
  await call(method("delete_retention_class"), { code }, { write: true });
}

export async function holdDoctypes(): Promise<DoctypeOptions> {
  return call<DoctypeOptions>(method("hold_doctypes"));
}

export async function findParties(text: string): Promise<PartyOptions> {
  return call<PartyOptions>(method("hold_parties"), { text });
}

export async function saveHold(data: LegalHoldIn): Promise<LegalHoldOut> {
  return call<LegalHoldOut>(method("save_legal_hold"), { ...data }, { write: true });
}

export async function releaseHold(name: string): Promise<LegalHoldOut> {
  return call<LegalHoldOut>(method("release_legal_hold"), { name }, { write: true });
}

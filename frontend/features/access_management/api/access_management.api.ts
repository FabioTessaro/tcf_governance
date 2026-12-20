// The accounts page's methods (SEC-BASE-010): the only code of this feature
// talking to the backend (FE-STR-008).
import { call, type ListFilter, type ListSort } from "@shared/frappe";

import type {
  AccountIn,
  AccountOut,
  AssignableRoles,
  ReviewExport,
} from "./access_management.api.types";

/** The list endpoint, for useTableList. */
export const ACCOUNTS = "tcf_governance.access_management.api.accounts";

const method = (name: string) => `tcf_governance.access_management.api.${name}`;

/** Every account the filters match, as CSV; the export is itself audited. */
export async function exportReview(query: {
  sort: ListSort[];
  filters: Record<string, ListFilter>;
}): Promise<ReviewExport> {
  return call<ReviewExport>(method("export_review"), { ...query }, { write: true });
}

/** The roles an Access Manager may grant here (Governance Settings). */
export async function assignable(): Promise<string[]> {
  return (await call<AssignableRoles>(method("assignable"))).roles;
}

export async function createAccount(data: AccountIn): Promise<AccountOut> {
  return call<AccountOut>(method("create_account"), { ...data }, { write: true });
}

export async function setEnabled(user: string, enabled: boolean): Promise<AccountOut> {
  return call<AccountOut>(method("set_enabled"), { user, enabled }, { write: true });
}

/** Set the account's assignable roles; its other roles stay. */
export async function setRoles(user: string, roles: string[]): Promise<AccountOut> {
  return call<AccountOut>(method("set_roles"), { user, roles }, { write: true });
}

/** Email the account a link to set its password. */
export async function sendLink(user: string): Promise<void> {
  await call(method("send_link"), { user }, { write: true });
}

/** Every role a System Manager may put on the assignable list. */
export async function roleOptions(): Promise<string[]> {
  return (await call<AssignableRoles>(method("role_options"))).roles;
}

export async function saveAssignable(roles: string[]): Promise<string[]> {
  return (await call<AssignableRoles>(method("save_assignable"), { roles }, { write: true })).roles;
}

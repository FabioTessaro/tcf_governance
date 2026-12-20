// The party directory's methods (DOM-PTY-001…011): the only code of this
// feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type {
  ExternalUsers,
  MemberIn,
  PartyIn,
  PartyOptions,
  PartyOut,
} from "./party_directory.api.types";

/** The list endpoint, for useTableList. */
export const PARTIES = "tcf_governance.party_directory.api.parties";

const method = (name: string) => `tcf_governance.party_directory.api.${name}`;

/** One party with its roles, identifiers and members. */
export async function party(name: string): Promise<PartyOut> {
  return call<PartyOut>(method("party"), { name });
}

/** The party types, identifier types and classification levels a form offers. */
export async function options(): Promise<PartyOptions> {
  return call<PartyOptions>(method("options"));
}

/** At most 20 external accounts whose id or name holds TEXT. */
export async function externalUsers(text: string): Promise<ExternalUsers> {
  return call<ExternalUsers>(method("external_users"), { text });
}

export async function saveParty(data: PartyIn): Promise<PartyOut> {
  return call<PartyOut>(method("save_party"), { ...data }, { write: true });
}

/** An existing external account joins, or a new one is invited by email. */
export async function addMember(data: MemberIn): Promise<PartyOut> {
  return call<PartyOut>(method("add_member"), { ...data }, { write: true });
}

/** End a membership today (one not started yet is removed). */
export async function endMember(name: string): Promise<PartyOut> {
  return call<PartyOut>(method("end_member"), { name }, { write: true });
}

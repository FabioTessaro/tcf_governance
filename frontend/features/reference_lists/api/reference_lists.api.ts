// The party reference lists' methods (DOM-PTY-011): the only code of this
// feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type {
  IdentifierTypeIn,
  IdentifierTypeOut,
  PartyTypeIn,
  PartyTypeOut,
} from "./reference_lists.api.types";

/** The list endpoints, for useTableList. */
export const PARTY_TYPES = "tcf_governance.reference_lists.api.party_types";
export const IDENTIFIER_TYPES = "tcf_governance.reference_lists.api.identifier_types";

const method = (name: string) => `tcf_governance.reference_lists.api.${name}`;

export async function savePartyType(data: PartyTypeIn, isNew: boolean): Promise<PartyTypeOut> {
  return call<PartyTypeOut>(
    method(isNew ? "create_party_type" : "update_party_type"),
    { ...data },
    { write: true },
  );
}

export async function saveIdentifierType(
  data: IdentifierTypeIn,
  isNew: boolean,
): Promise<IdentifierTypeOut> {
  return call<IdentifierTypeOut>(
    method(isNew ? "create_identifier_type" : "update_identifier_type"),
    { ...data },
    { write: true },
  );
}

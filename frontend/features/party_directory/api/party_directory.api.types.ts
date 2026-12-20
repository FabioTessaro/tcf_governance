// GENERATED — do not edit; source: tcf_governance/party_directory/schemas.py; generator: tcf_core.sdk.schemas_export

/** An external account to choose. */
export interface ExternalUser {
  user: string;
  full_name?: null | string;
}

/** At most 20 matching external accounts. */
export interface ExternalUsers {
  items: ExternalUser[];
}

/** An identifier of the party (VAT number, registration number…). */
export interface IdentifierIO {
  identifier_type: string;
  value: string;
  valid_from?: null | string;
  valid_to?: null | string;
}

/** A new member: an existing external account (user), or a new one invited by email. */
export interface MemberIn {
  party: string;
  user?: null | string;
  email?: null | string;
  first_name?: null | string;
  last_name?: null | string;
  member_role?: null | string;
  is_primary?: boolean;
  valid_from?: null | string;
}

/** An external user who acts for the party. */
export interface MemberOut {
  name: string;
  user: string;
  full_name?: null | string;
  member_role?: null | string;
  is_primary: boolean;
  valid_from?: null | string;
  valid_to?: null | string;
  active: boolean;
}

/** A membership, by its id. */
export interface MemberRef {
  name: string;
}

/** A choice: its value and what people call it. */
export interface Option {
  value: string;
  label: string;
}

/** A new party (no name), or the new values of one. */
export interface PartyIn {
  name?: null | string;
  party_name: string;
  kind: "Organisation" | "Person";
  status?: "Active" | "Inactive";
  parent_party?: null | string;
  classification: string;
  roles?: PartyRoleIO[];
  identifiers?: IdentifierIO[];
}

/** One page of parties. */
export interface PartyListPage {
  items: PartyRow[];
  total: number;
  page: number;
}

/** What the party form offers. */
export interface PartyOptions {
  party_types: Option[];
  identifier_types: Option[];
  classifications: Option[];
}

/** A party with its types, identifiers and members. */
export interface PartyOut {
  name: string;
  party_name: string;
  kind: string;
  status: string;
  parent_party?: null | string;
  classification: string;
  roles: PartyRoleIO[];
  identifiers: IdentifierIO[];
  screening_status?: null | string;
  screening_checked_on?: null | string;
  members: MemberOut[];
}

/** A party, by its id. */
export interface PartyRef {
  name: string;
}

/** A party type the party holds, over a period. */
export interface PartyRoleIO {
  party_type: string;
  valid_from?: null | string;
  valid_to?: null | string;
}

/** One party in the directory. */
export interface PartyRow {
  name: string;
  party_name: string;
  kind: string;
  status: string;
  classification: string;
  types: string[];
}

/** External accounts whose id or name holds the text. */
export interface UserSearch {
  text?: string;
}

// GENERATED — do not edit; source: tcf_governance/reference_lists/schemas.py; generator: tcf_core.sdk.schemas_export

/** A new identifier type, or the new values of one; the code never changes. */
export interface IdentifierTypeIn {
  code: string;
  label: string;
  validation_pattern?: null | string;
}

/** A kind of identifier a party may hold (VAT number, DUNS, ...). */
export interface IdentifierTypeOut {
  code: string;
  label: string;
  validation_pattern?: null | string;
}

/** One page of identifier types. */
export interface IdentifierTypePage {
  items: IdentifierTypeOut[];
  total: number;
  page: number;
}

/** A new party type, or the new values of one; the code never changes. */
export interface PartyTypeIn {
  code: string;
  label: string;
  profile_doctype?: null | string;
  is_active?: boolean;
}

/** A role a party plays (customer, supplier, ...). */
export interface PartyTypeOut {
  code: string;
  label: string;
  profile_doctype?: null | string;
  is_active: boolean;
}

/** One page of party types. */
export interface PartyTypePage {
  items: PartyTypeOut[];
  total: number;
  page: number;
}

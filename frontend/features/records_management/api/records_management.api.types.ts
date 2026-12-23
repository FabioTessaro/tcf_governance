// GENERATED — do not edit; source: tcf_governance/records_management/schemas.py; generator: tcf_core.sdk.schemas_export

export interface CodeIn {
  code: string;
}

export interface DoctypeOption {
  value: string;
  app: string;
}

/** The business doctypes a hold may name (those with a retention declaration). */
export interface DoctypeOptions {
  items: DoctypeOption[];
}

export interface HoldName {
  name: string;
}

/** A new hold (NAME empty) or the new values of an active one. */
export interface LegalHoldIn {
  name?: null | string;
  title: string;
  hold_owner?: null | string;
  scope_type: "Record" | "Doctype" | "Party";
  reference_doctype?: null | string;
  reference_name?: null | string;
  party?: null | string;
  from_date?: null | string;
  to_date?: null | string;
  reason: string;
}

export interface LegalHoldOut {
  name: string;
  title: string;
  status: string;
  hold_owner: string;
  scope_type: string;
  reference_doctype?: null | string;
  reference_name?: null | string;
  party?: null | string;
  party_name?: null | string;
  from_date?: null | string;
  to_date?: null | string;
  reason: string;
  released_on?: null | string;
  released_by?: null | string;
}

/** One page of legal holds. */
export interface LegalHoldPage {
  items: LegalHoldOut[];
  total: number;
  page: number;
}

export interface PartyOption {
  value: string;
  label: string;
}

export interface PartyOptions {
  items: PartyOption[];
}

/** Parties a hold may name, by name or code. */
export interface PartySearch {
  text?: string;
}

/** A new class (NEW) or the new values of one; its code never changes. */
export interface RetentionClassIn {
  new?: boolean;
  code: string;
  label: string;
  description?: null | string;
  retention_period?: number;
  period_unit: "years" | "months" | "permanent";
  trigger: "creation" | "closure" | "release" | "end of product life";
  disposition: "destroy" | "anonymise" | "archive" | "review";
  classification?: null | string;
}

export interface RetentionClassOut {
  code: string;
  label: string;
  description?: null | string;
  retention_period: number;
  period_unit: string;
  trigger: string;
  disposition: string;
  classification?: null | string;
  used_by: string[];
  can_delete: boolean;
}

/** One page of retention classes. */
export interface RetentionClassPage {
  items: RetentionClassOut[];
  total: number;
  page: number;
}

// GENERATED — do not edit; source: tcf_governance/classification_levels/schemas.py; generator: tcf_core.sdk.schemas_export

/** A new authorisation. */
export interface AuthorisationIn {
  user: string;
  classification_level: string;
  reason: string;
  valid_from?: null | string;
  valid_to?: null | string;
}

/** One user's authorisation for one level, over a period. */
export interface AuthorisationOut {
  name: string;
  user: string;
  full_name?: null | string;
  classification_level: string;
  reason: string;
  valid_from: string;
  valid_to?: null | string;
  granted_by?: null | string;
  active: boolean;
}

/** One page of authorisations. */
export interface AuthorisationPage {
  items: AuthorisationOut[];
  total: number;
  page: number;
}

/** An authorisation, by its name. */
export interface AuthorisationRef {
  name: string;
}

/** A new level, or the new values of one; the code never changes. */
export interface LevelIn {
  code: string;
  label: string;
  rank: number;
  audit_reads?: boolean;
  requires_authorisation?: boolean;
  restricted_search?: boolean;
  allowed_storage_classes?: string[];
  default_retention_class?: null | string;
}

/** What a level's form offers: the site's storage classes and retention classes. */
export interface LevelOptions {
  storage_classes: string[];
  retention_classes: Option[];
}

/** One level of the classification scheme. */
export interface LevelOut {
  code: string;
  label: string;
  rank: number;
  audit_reads: boolean;
  requires_authorisation: boolean;
  restricted_search: boolean;
  allowed_storage_classes: string[];
  default_retention_class?: null | string;
}

/** One page of classification levels. */
export interface LevelPage {
  items: LevelOut[];
  total: number;
  page: number;
}

/** A choice: its value and what people call it. */
export interface Option {
  value: string;
  label: string;
}

/** An account to choose. */
export interface UserOption {
  user: string;
  full_name?: null | string;
}

/** At most 20 matching accounts. */
export interface UserOptions {
  items: UserOption[];
}

/** Accounts whose id or name holds the text. */
export interface UserSearch {
  text?: string;
}

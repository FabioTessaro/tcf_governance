// GENERATED — do not edit; source: tcf_governance/access_management/schemas.py; generator: tcf_core.sdk.schemas_export

/** A new internal account; it sets its password from the emailed link. */
export interface AccountIn {
  email: string;
  first_name: string;
  last_name?: null | string;
  roles?: string[];
  send_link?: boolean;
}

/** One account of the access review, and whether the reader may change it. */
export interface AccountOut {
  user: string;
  full_name?: null | string;
  user_type: string;
  enabled: boolean;
  roles: string[];
  parties: string[];
  service_account: boolean;
  last_login?: null | string;
  last_active?: null | string;
  manageable: boolean;
}

/** One page of the access review. */
export interface AccountPage {
  items: AccountOut[];
  total: number;
  page: number;
}

/** An account, by its id. */
export interface AccountRef {
  user: string;
}

/** A new list of assignable roles. */
export interface AssignableIn {
  roles: string[];
}

/** The roles the Access Manager may grant and revoke. */
export interface AssignableRoles {
  roles: string[];
}

/** Turn an account on or off. */
export interface EnabledIn {
  user: string;
  enabled: boolean;
}

/** The access review as CSV, filtered as the table is. */
export interface ReviewExport {
  filename: string;
  content: string;
}

/** The assignable roles an account should hold; its other roles stay. */
export interface RolesIn {
  user: string;
  roles: string[];
}

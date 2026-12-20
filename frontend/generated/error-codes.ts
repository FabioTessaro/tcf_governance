// GENERATED — do not edit; source: tcf_governance/access_management/errors.py, tcf_governance/integration_clients/errors.py; generator: tcf_core.sdk.errors_export

/** Every error code of this app's catalog (guide 30). */
export type ErrorCode =
  | "tcf_governance.access.account_exists"
  | "tcf_governance.access.own_account"
  | "tcf_governance.access.protected_account"
  | "tcf_governance.access.role_never_assignable"
  | "tcf_governance.access.role_not_assignable"
  | "tcf_governance.integrations.client_exists"
  | "tcf_governance.integrations.party_fixed";

/** The params of each code. */
export interface ErrorParams {
  "tcf_governance.access.account_exists": Record<string, never>;
  "tcf_governance.access.own_account": Record<string, never>;
  "tcf_governance.access.protected_account": Record<string, never>;
  "tcf_governance.access.role_never_assignable": { role: string };
  "tcf_governance.access.role_not_assignable": { role: string };
  "tcf_governance.integrations.client_exists": Record<string, never>;
  "tcf_governance.integrations.party_fixed": Record<string, never>;
}

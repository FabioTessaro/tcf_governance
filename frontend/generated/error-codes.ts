// GENERATED — do not edit; source: tcf_governance/access_management/errors.py, tcf_governance/data_subject_requests/errors.py, tcf_governance/integration_clients/errors.py, tcf_governance/records_management/errors.py; generator: tcf_core.sdk.errors_export

/** Every error code of this app's catalog (guide 30). */
export type ErrorCode =
  | "tcf_governance.access.account_exists"
  | "tcf_governance.access.own_account"
  | "tcf_governance.access.protected_account"
  | "tcf_governance.access.role_never_assignable"
  | "tcf_governance.access.role_not_assignable"
  | "tcf_governance.integrations.client_exists"
  | "tcf_governance.integrations.party_fixed"
  | "tcf_governance.privacy.already_extended"
  | "tcf_governance.privacy.already_open"
  | "tcf_governance.privacy.extension_too_late"
  | "tcf_governance.privacy.no_subject"
  | "tcf_governance.privacy.not_a_person"
  | "tcf_governance.privacy.not_exported"
  | "tcf_governance.privacy.not_restricted"
  | "tcf_governance.privacy.own_request"
  | "tcf_governance.privacy.recipients_required"
  | "tcf_governance.privacy.representative_evidence"
  | "tcf_governance.privacy.requester_not_told"
  | "tcf_governance.privacy.subject_required"
  | "tcf_governance.privacy.wrong_status"
  | "tcf_governance.records.class_exists"
  | "tcf_governance.records.class_in_use";

/** The params of each code. */
export interface ErrorParams {
  "tcf_governance.access.account_exists": Record<string, never>;
  "tcf_governance.access.own_account": Record<string, never>;
  "tcf_governance.access.protected_account": Record<string, never>;
  "tcf_governance.access.role_never_assignable": { role: string };
  "tcf_governance.access.role_not_assignable": { role: string };
  "tcf_governance.integrations.client_exists": Record<string, never>;
  "tcf_governance.integrations.party_fixed": Record<string, never>;
  "tcf_governance.privacy.already_extended": Record<string, never>;
  "tcf_governance.privacy.already_open": Record<string, never>;
  "tcf_governance.privacy.extension_too_late": Record<string, never>;
  "tcf_governance.privacy.no_subject": Record<string, never>;
  "tcf_governance.privacy.not_a_person": Record<string, never>;
  "tcf_governance.privacy.not_exported": Record<string, never>;
  "tcf_governance.privacy.not_restricted": Record<string, never>;
  "tcf_governance.privacy.own_request": Record<string, never>;
  "tcf_governance.privacy.recipients_required": Record<string, never>;
  "tcf_governance.privacy.representative_evidence": Record<string, never>;
  "tcf_governance.privacy.requester_not_told": Record<string, never>;
  "tcf_governance.privacy.subject_required": Record<string, never>;
  "tcf_governance.privacy.wrong_status": Record<string, never>;
  "tcf_governance.records.class_exists": Record<string, never>;
  "tcf_governance.records.class_in_use": Record<string, never>;
}

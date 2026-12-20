// GENERATED — do not edit; source: tcf_governance/audit_trail/schemas.py; generator: tcf_core.sdk.schemas_export

/** One audit event as the auditor reads it. */
export interface AuditEventOut {
  name: string;
  timestamp: string;
  event: string;
  category: string;
  user: string;
  impersonated_by?: null | string;
  channel: string;
  ref_doctype?: null | string;
  ref_name?: null | string;
  reason?: null | string;
  changes?: Record<string, unknown> | null;
  data?: Record<string, unknown> | null;
  ip?: null | string;
  trace_id?: null | string;
  stream: string;
  seq: number;
}

/** One page of audit events. */
export interface AuditEventPage {
  items: AuditEventOut[];
  total: number;
  page: number;
}

/** The events a query matches, as a CSV file. */
export interface AuditExport {
  filename: string;
  content: string;
}

/** The last daily check of the audit chain; `checked` false before the first. */
export interface ChainCheck {
  checked: boolean;
  verified_at?: null | string;
  intact?: boolean | null;
  first_bad_seq?: null | number;
}

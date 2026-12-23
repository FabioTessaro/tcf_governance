// GENERATED — do not edit; source: tcf_governance/data_subject_requests/schemas.py; generator: tcf_core.sdk.schemas_export

export interface CloseIn {
  name: string;
  recipients_note?: null | string;
}

export interface EventOut {
  on: string;
  event: string;
  by_user?: null | string;
  note?: null | string;
}

export interface ExecuteIn {
  name: string;
  export_format?: "pdf" | "json" | null;
}

/** Keep one record from the erasure, and why (GDPR Art. 17(3)). */
export interface ExemptionIn {
  name: string;
  row: string;
  exemption: "" | "Legal retention" | "Legal claims" | "Third-party rights" | "Legal hold";
  note?: null | string;
}

/** Where to download the export; each request for it is audited. */
export interface ExportLink {
  url: string;
  file_name: string;
}

export interface ExtendIn {
  name: string;
  reason: string;
  told_on?: null | string;
}

export interface FileChoiceIn {
  name: string;
  row: string;
  erase: boolean;
}

/** A file attached to one of those records. */
export interface FileOut {
  row: string;
  file: string;
  file_name?: null | string;
  ref_doctype?: null | string;
  ref_name?: null | string;
  erase: boolean;
  outcome?: null | string;
}

export interface IdentityIn {
  name: string;
  method: "Known contact details" | "Document shown, not kept" | "Other";
  note?: null | string;
}

/** Lift a restriction; the person is told first (GDPR Art. 18(3)): by e-mail, or on */
export interface LiftIn {
  name: string;
  reason: string;
  told_on?: null | string;
}

export interface MyRequest {
  name: string;
  request_type: string;
  status: string;
  received_on: string;
  due_on?: null | string;
  response_sent_on?: null | string;
  export_ready: boolean;
  can_withdraw: boolean;
}

/** A request a signed-in person makes about their own data. */
export interface MyRequestIn {
  request_type: "Access" | "Portability" | "Rectification" | "Erasure" | "Restriction" | "Other";
  details?: null | string;
}

export interface MyRequests {
  items: MyRequest[];
}

export interface NameIn {
  name: string;
}

/** An action with a note for the timeline. */
export interface NoteIn {
  name: string;
  note?: null | string;
}

/** What the person asks, and where their data was searched by hand. */
export interface NotesIn {
  name: string;
  details?: null | string;
  manual_search?: null | string;
  requester_email?: null | string;
}

/** An action that needs a reason. */
export interface ReasonIn {
  name: string;
  reason: string;
}

/** A record found holding the person's data, and what happened to it. */
export interface RecordOut {
  row: string;
  app?: null | string;
  ref_doctype: string;
  ref_name: string;
  parent_doctype?: null | string;
  parent_name?: null | string;
  fields: string[];
  exemption?: null | string;
  exemption_note?: null | string;
  outcome?: null | string;
  outcome_reason?: null | string;
  rectified_by?: null | string;
  rectified_on?: null | string;
}

export interface RejectIn {
  name: string;
  reason: string;
  duplicate_of?: null | string;
  excessive?: boolean;
}

/** A request the Data Protection Officer records, from any channel. */
export interface RequestIn {
  request_type: "Access" | "Portability" | "Rectification" | "Erasure" | "Restriction" | "Other";
  channel: "Portal" | "Email" | "Letter" | "Phone" | "In person" | "Other";
  received_on?: null | string;
  subject_kind: "user" | "party" | "none";
  user?: null | string;
  party?: null | string;
  requester_name: string;
  requester_email?: null | string;
  requester_language?: null | string;
  on_behalf?: boolean;
  representative_name?: null | string;
  authority_evidence?: null | string;
  details?: null | string;
}

/** A request in full. MASKED: the reader may not see who asks (the Auditor): every field */
export interface RequestOut {
  name: string;
  request_type: string;
  status: string;
  channel: string;
  received_on: string;
  due_on?: null | string;
  overdue: boolean;
  days_left?: null | number;
  paused_days: number;
  paused_since?: null | string;
  extended: boolean;
  extension_reason?: null | string;
  subject_kind: string;
  handler?: null | string;
  duplicate_of?: null | string;
  excessive: boolean;
  identity_method?: null | string;
  identity_verified_on?: null | string;
  restriction?: null | string;
  restricted: boolean;
  export_format?: null | string;
  export_ready: boolean;
  response_channel?: null | string;
  response_sent_on?: null | string;
  recipients_note?: null | string;
  closed_on?: null | string;
  close_reason?: null | string;
  masked: boolean;
  user?: null | string;
  party?: null | string;
  requester_name?: null | string;
  requester_email?: null | string;
  requester_language?: null | string;
  on_behalf: boolean;
  representative_name?: null | string;
  authority_evidence?: null | string;
  identity_note?: null | string;
  details?: null | string;
  manual_search?: null | string;
  response_summary?: null | string;
  records: RecordOut[];
  files: FileOut[];
  events: EventOut[];
  actions: (
    | "ask_requester"
    | "resume"
    | "verify_identity"
    | "locate"
    | "execute"
    | "restrict"
    | "lift_restriction"
    | "extend"
    | "send_response"
    | "close"
    | "reject"
    | "withdraw"
  )[];
}

/** One page of requests. */
export interface RequestPage {
  items: RequestRow[];
  total: number;
  page: number;
}

/** One request in the list; the requester is None for readers who may not see who asks. */
export interface RequestRow {
  name: string;
  request_type: string;
  status: string;
  received_on: string;
  due_on?: null | string;
  overdue: boolean;
  extended: boolean;
  subject_kind: string;
  requester_name?: null | string;
  handler?: null | string;
}

export interface ResponseIn {
  name: string;
  summary: string;
  channel: "Portal" | "Email" | "Letter" | "Other";
}

export interface RowIn {
  name: string;
  row: string;
}

export interface SubjectOption {
  value: string;
  label: string;
}

export interface SubjectOptions {
  items: SubjectOption[];
}

/** Accounts, or parties that are people, whose id or name holds the text. */
export interface SubjectSearch {
  kind: "user" | "party";
  text?: string;
}

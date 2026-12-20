// GENERATED — do not edit; source: tcf_governance/file_controls/schemas.py; generator: tcf_core.sdk.schemas_export

export interface Policies {
  items: PolicyRow[];
}

/** One file policy of an installed app, or core's default. */
export interface PolicyRow {
  id: string;
  app: string;
  feature?: null | string;
  doctype?: null | string;
  field?: null | string;
  declared: PolicyValues;
  effective: PolicyValues;
  tightened: boolean;
}

/** The values a policy can be tightened on. */
export interface PolicyValues {
  max_size: number;
  antivirus: string;
  allowed_types: null | string[];
  storage_class: string;
  retention_class: string;
}

/** One page of the files the antivirus has not released. */
export interface QuarantinePage {
  items: QuarantinedFile[];
  total: number;
  page: number;
}

/** A file the antivirus has not released, as core's sdk lists it: metadata only. Its own */
export interface QuarantinedFile {
  name: string;
  file_name?: null | string;
  uploaded_by: string;
  uploaded_on: string;
  size?: null | number;
  content_type?: null | string;
  scan_status: string;
  scan_detail?: null | string;
  source?: null | string;
  storage_class?: null | string;
  classification?: null | string;
  attached_to_doctype?: null | string;
  attached_to_name?: null | string;
}

/** A policy's tightening; every value empty removes it. */
export interface TighteningIn {
  policy: string;
  max_size?: null | number;
  antivirus?: "async" | "required" | null;
  allowed_types?: null | string[];
}

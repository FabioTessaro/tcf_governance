// GENERATED — do not edit; source: tcf_governance/security_incidents/schemas.py; generator: tcf_core.sdk.schemas_export

/** A new incident (NAME empty) or the new values of one; the milestones' deadlines are */
export interface IncidentIn {
  name?: null | string;
  title: string;
  status?: "Candidate" | "Open" | "Contained" | "Closed" | "Dismissed";
  severity?: "Unassessed" | "Low" | "Medium" | "High" | "Critical";
  detected_at?: null | string;
  classification?: null | string;
  affected_systems?: null | string;
  affected_data?: null | string;
  personal_data_involved?: boolean;
  actively_exploited_vulnerability?: boolean;
  description?: null | string;
  resolution?: null | string;
  corrective_measure_on?: null | string;
  authority_notified_on?: null | string;
  early_warning_sent_on?: null | string;
  notification_sent_on?: null | string;
  final_report_sent_on?: null | string;
  cra_early_warning_sent_on?: null | string;
  cra_notification_sent_on?: null | string;
  cra_final_report_sent_on?: null | string;
}

export interface IncidentName {
  name: string;
}

export interface IncidentOut {
  name: string;
  title: string;
  status: string;
  severity: string;
  detected_at?: null | string;
  source?: null | string;
  detector_key?: null | string;
  classification?: null | string;
  affected_systems?: null | string;
  affected_data?: null | string;
  personal_data_involved: boolean;
  breach_tasks_created: boolean;
  actively_exploited_vulnerability: boolean;
  description?: null | string;
  evidence?: null | string;
  resolution?: null | string;
  corrective_measure_on?: null | string;
  closed_on?: null | string;
  milestones: Milestone[];
  can_edit: boolean;
}

/** One page of incidents. */
export interface IncidentPage {
  items: IncidentRow[];
  total: number;
  page: number;
}

export interface IncidentRow {
  name: string;
  title: string;
  status: string;
  severity: string;
  detected_at?: null | string;
  source?: null | string;
  personal_data_involved: boolean;
  next_due?: null | string;
  overdue: boolean;
}

/** A reporting deadline (GDPR, NIS2, CRA) and when it was met. */
export interface Milestone {
  key: string;
  due: string;
  done_on?: null | string;
  overdue: boolean;
}

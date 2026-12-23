// Data-subject requests (SEC-PRIV-004): the only code of this feature talking
// to the backend (FE-STR-008). The officer's pages and the person's own
// "My data" page.
import { call } from "@shared/frappe";

import type {
  ExportLink,
  MyRequest,
  MyRequestIn,
  MyRequests,
  RequestIn,
  RequestOut,
  SubjectOptions,
} from "./data_subject_requests.api.types";

/** The list endpoint, for useTableList. */
export const REQUESTS = "tcf_governance.data_subject_requests.api.requests";

const method = (name: string) => `tcf_governance.data_subject_requests.api.${name}`;

export type RequestAction = RequestOut["actions"][number];

export async function loadRequest(name: string): Promise<RequestOut> {
  return call<RequestOut>(method("request"), { name });
}

export async function createRequest(data: RequestIn): Promise<RequestOut> {
  return call<RequestOut>(method("create_request"), { ...data }, { write: true });
}

/** Any of the request's actions, and the notes, exemptions and choices of files. */
export async function act(
  action: RequestAction | "update_notes" | "set_exemption" | "choose_file" | "mark_rectified",
  data: Record<string, unknown>,
): Promise<RequestOut> {
  return call<RequestOut>(method(action), data, { write: true });
}

export async function exportLink(name: string): Promise<ExportLink> {
  return call<ExportLink>(method("export_link"), { name });
}

export async function myRequests(): Promise<MyRequests> {
  return call<MyRequests>(method("my_requests"));
}

export async function createMyRequest(data: MyRequestIn): Promise<MyRequest> {
  return call<MyRequest>(method("create_my_request"), { ...data }, { write: true });
}

export async function withdrawMyRequest(name: string): Promise<MyRequests> {
  return call<MyRequests>(method("withdraw_my_request"), { name }, { write: true });
}

export async function myExportLink(name: string): Promise<ExportLink> {
  return call<ExportLink>(method("my_export_link"), { name });
}

export async function findSubjects(kind: "user" | "party", text: string): Promise<SubjectOptions> {
  return call<SubjectOptions>(method("subjects"), { kind, text });
}

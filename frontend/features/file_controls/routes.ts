import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const FILE_POLICIES_ROUTE = "governance-file-policies";
export const QUARANTINE_ROUTE = "governance-quarantine";

export const fileReaders = [roles.SECURITY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const fileRoutes: RouteRecordRaw[] = [
  {
    path: "file-policies",
    name: FILE_POLICIES_ROUTE,
    component: () => import("./views/FilePoliciesView"),
    meta: { title: "tcf_governance.file_controls.policies.title", roles: fileReaders },
  },
  {
    path: "quarantine",
    name: QUARANTINE_ROUTE,
    component: () => import("./views/QuarantineView"),
    meta: { title: "tcf_governance.file_controls.quarantine.title", roles: fileReaders },
  },
];

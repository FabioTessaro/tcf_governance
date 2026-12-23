import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const RETENTION_CLASSES_ROUTE = "governance-retention-classes";
export const LEGAL_HOLDS_ROUTE = "governance-legal-holds";

export const recordsEditors = [roles.RECORDS_MANAGER, SYSTEM_MANAGER];
const readers = [...recordsEditors, roles.AUDITOR];

export const recordsRoutes: RouteRecordRaw[] = [
  {
    path: "records/retention-classes",
    name: RETENTION_CLASSES_ROUTE,
    component: () => import("./views/RetentionClassesView"),
    meta: { title: "tcf_governance.records_management.classes.title", roles: readers },
  },
  {
    path: "records/legal-holds",
    name: LEGAL_HOLDS_ROUTE,
    component: () => import("./views/LegalHoldsView"),
    meta: { title: "tcf_governance.records_management.holds.title", roles: readers },
  },
];

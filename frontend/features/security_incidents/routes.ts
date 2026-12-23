import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const INCIDENTS_ROUTE = "governance-incidents";

export const incidentEditors = [
  roles.SECURITY_MANAGER,
  roles.DATA_PROTECTION_OFFICER,
  SYSTEM_MANAGER,
];
const readers = [...incidentEditors, roles.AUDITOR];

export const incidentRoutes: RouteRecordRaw[] = [
  {
    path: "incidents",
    name: INCIDENTS_ROUTE,
    component: () => import("./views/IncidentsView"),
    meta: { title: "tcf_governance.security_incidents.title", roles: readers },
  },
];

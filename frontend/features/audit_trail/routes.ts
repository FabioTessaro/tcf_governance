import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const AUDIT_TRAIL = "governance-audit-trail";

export const auditTrailRoutes: RouteRecordRaw[] = [
  {
    path: "audit-trail",
    name: AUDIT_TRAIL,
    component: () => import("./views/AuditTrailView"),
    meta: { title: "tcf_governance.audit_trail.title", roles: [roles.AUDITOR, SYSTEM_MANAGER] },
  },
];

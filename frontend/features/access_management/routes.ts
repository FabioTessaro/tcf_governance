import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const ACCOUNTS_ROUTE = "governance-accounts";
export const ASSIGNABLE_ROUTE = "governance-assignable-roles";

export const accessReaders = [roles.ACCESS_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const accessRoutes: RouteRecordRaw[] = [
  {
    path: "accounts",
    name: ACCOUNTS_ROUTE,
    component: () => import("./views/AccountsView"),
    meta: { title: "tcf_governance.access_management.accounts.title", roles: accessReaders },
  },
  {
    path: "assignable-roles",
    name: ASSIGNABLE_ROUTE,
    component: () => import("./views/AssignableRolesView"),
    meta: { title: "tcf_governance.access_management.assignable.title", roles: accessReaders },
  },
];

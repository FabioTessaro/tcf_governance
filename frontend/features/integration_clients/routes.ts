import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const CLIENTS_ROUTE = "governance-integration-clients";

export const clientReaders = [roles.INTEGRATION_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const clientRoutes: RouteRecordRaw[] = [
  {
    path: "integration-clients",
    name: CLIENTS_ROUTE,
    component: () => import("./views/ClientsView"),
    meta: { title: "tcf_governance.integration_clients.title", roles: clientReaders },
  },
];

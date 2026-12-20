import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const PARTIES_ROUTE = "governance-parties";

export const partyReaders = [roles.PARTY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const partyRoutes: RouteRecordRaw[] = [
  {
    path: "parties",
    name: PARTIES_ROUTE,
    component: () => import("./views/PartiesView"),
    meta: { title: "tcf_governance.party_directory.title", roles: partyReaders },
  },
];

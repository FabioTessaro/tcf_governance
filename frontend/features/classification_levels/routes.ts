import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const LEVELS_ROUTE = "governance-classification-levels";
export const AUTHORISATIONS_ROUTE = "governance-authorisations";

const readers = [roles.SECURITY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const classificationRoutes: RouteRecordRaw[] = [
  {
    path: "classification-levels",
    name: LEVELS_ROUTE,
    component: () => import("./views/LevelsView"),
    meta: { title: "tcf_governance.classification_levels.levels.title", roles: readers },
  },
  {
    path: "authorisations",
    name: AUTHORISATIONS_ROUTE,
    component: () => import("./views/AuthorisationsView"),
    meta: { title: "tcf_governance.classification_levels.authorisations.title", roles: readers },
  },
];

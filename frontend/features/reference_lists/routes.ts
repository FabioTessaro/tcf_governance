import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const PARTY_TYPES_ROUTE = "governance-party-types";
export const IDENTIFIER_TYPES_ROUTE = "governance-identifier-types";

const readers = [roles.PARTY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

export const referenceListRoutes: RouteRecordRaw[] = [
  {
    path: "party-types",
    name: PARTY_TYPES_ROUTE,
    component: () => import("./views/PartyTypesView"),
    meta: { title: "tcf_governance.reference_lists.party_types.title", roles: readers },
  },
  {
    path: "identifier-types",
    name: IDENTIFIER_TYPES_ROUTE,
    component: () => import("./views/IdentifierTypesView"),
    meta: { title: "tcf_governance.reference_lists.identifier_types.title", roles: readers },
  },
];

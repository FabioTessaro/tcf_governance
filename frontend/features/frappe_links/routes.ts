import type { RouteRecordRaw } from "vue-router";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const FRAPPE_LINKS_ROUTE = "governance-frappe";

export const frappeLinkRoutes: RouteRecordRaw[] = [
  {
    path: "frappe",
    name: FRAPPE_LINKS_ROUTE,
    component: () => import("./views/FrappeLinksView"),
    meta: { title: "tcf_governance.frappe_links.title", roles: [SYSTEM_MANAGER] },
  },
];

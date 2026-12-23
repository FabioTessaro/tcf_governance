import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const REQUESTS_ROUTE = "governance-privacy-requests";
export const REQUEST_ROUTE = "governance-privacy-request";
export const MY_DATA_ROUTE = "governance-my-data";

export const requestHandlers = [roles.DATA_PROTECTION_OFFICER, SYSTEM_MANAGER];
export const requestReaders = [...requestHandlers, roles.AUDITOR];

export const requestRoutes: RouteRecordRaw[] = [
  {
    path: "privacy/requests",
    name: REQUESTS_ROUTE,
    component: () => import("./views/RequestsView"),
    meta: { title: "tcf_governance.data_subject_requests.title", roles: requestReaders },
  },
  {
    path: "privacy/requests/:name",
    name: REQUEST_ROUTE,
    component: () => import("./views/RequestView"),
    props: true,
    meta: { title: "tcf_governance.data_subject_requests.title", roles: requestReaders },
  },
  {
    // Anyone who opens the app: their own requests (GDPR Art. 12(2)). The API
    // serves everyone signed in, for the account menu to come (TODO(core)).
    path: "my-data",
    name: MY_DATA_ROUTE,
    component: () => import("./views/MyDataView"),
    meta: { title: "tcf_governance.data_subject_requests.my_data.title" },
  },
];

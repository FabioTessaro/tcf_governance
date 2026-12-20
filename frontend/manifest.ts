// What tcf_governance renders in the portal (CT-REG, guide 33). The id equals the
// `portal_apps` hook id in tcf_governance/hooks.py (CT-REG-003). Routes come from
// the features (features/<feature>/routes.ts), views lazy-loaded; the app's
// home opens the first page the user's roles reach.
import type { RouteRecordRaw } from "vue-router";

import { defineApp, hasAnyRole, type NavItem } from "@sdk";
import { roles } from "@shared/constants";
import { boot } from "@shared/frappe";

import { AUDIT_TRAIL, auditTrailRoutes } from "./features/audit_trail";
import {
  AUTHORISATIONS_ROUTE,
  LEVELS_ROUTE,
  classificationRoutes,
} from "./features/classification_levels";
import { FRAPPE_LINKS_ROUTE, frappeLinkRoutes } from "./features/frappe_links";
import {
  IDENTIFIER_TYPES_ROUTE,
  PARTY_TYPES_ROUTE,
  referenceListRoutes,
} from "./features/reference_lists";
import { SYSTEM_MANAGER } from "./shared/roles";

const security = [roles.SECURITY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];
const references = [roles.PARTY_MANAGER, roles.AUDITOR, SYSTEM_MANAGER];

const audit: NavItem[] = [
  {
    label: "tcf_governance.nav.audit_trail",
    icon: "history",
    to: AUDIT_TRAIL,
    roles: [roles.AUDITOR, SYSTEM_MANAGER],
  },
];
const classification: NavItem[] = [
  { label: "tcf_governance.nav.levels", icon: "shield", to: LEVELS_ROUTE, roles: security },
  {
    label: "tcf_governance.nav.authorisations",
    icon: "verified_user",
    to: AUTHORISATIONS_ROUTE,
    roles: security,
  },
];
const referenceLists: NavItem[] = [
  {
    label: "tcf_governance.nav.party_types",
    icon: "category",
    to: PARTY_TYPES_ROUTE,
    roles: references,
  },
  {
    label: "tcf_governance.nav.identifier_types",
    icon: "badge",
    to: IDENTIFIER_TYPES_ROUTE,
    roles: references,
  },
];
const platform: NavItem[] = [
  {
    label: "tcf_governance.nav.frappe",
    icon: "settings",
    to: FRAPPE_LINKS_ROUTE,
    roles: [SYSTEM_MANAGER],
  },
];

/** The first entry, in navigation order, that the user's roles open. */
export function homeRoute(userRoles: readonly string[]): string {
  const entries = [...audit, ...classification, ...referenceLists, ...platform];
  return (
    (entries.find((entry) => hasAnyRole(userRoles, entry.roles)) ?? audit[0])?.to ?? AUDIT_TRAIL
  );
}

const home: RouteRecordRaw = {
  path: "",
  name: "governance-home",
  redirect: () => ({ name: homeRoute(boot.session?.roles ?? []) }),
};

export default defineApp({
  id: "tcf_governance",
  title: "tcf_governance.app.title",
  icon: "admin_panel_settings",
  basePath: "/governance",
  roles: [SYSTEM_MANAGER, roles.AUDITOR, roles.PARTY_MANAGER, roles.SECURITY_MANAGER],
  navigation: [
    { label: "tcf_governance.nav.audit", items: audit },
    { label: "tcf_governance.nav.classification", items: classification },
    { label: "tcf_governance.nav.reference_lists", items: referenceLists },
    { label: "tcf_governance.nav.platform", items: platform },
  ],
  routes: [
    home,
    ...auditTrailRoutes,
    ...classificationRoutes,
    ...referenceListRoutes,
    ...frappeLinkRoutes,
  ],
  recordRoutes: {},
});

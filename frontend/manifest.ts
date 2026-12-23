// What tcf_governance renders in the portal (CT-REG, guide 33). The id equals the
// `portal_apps` hook id in tcf_governance/hooks.py (CT-REG-003). Routes come from
// the features (features/<feature>/routes.ts), views lazy-loaded; the app's
// home opens the first page the user's roles reach.
import type { RouteRecordRaw } from "vue-router";

import { defineApp, hasAnyRole, type NavItem } from "@sdk";
import { roles } from "@shared/constants";
import { boot } from "@shared/frappe";

import {
  ACCOUNTS_ROUTE,
  ASSIGNABLE_ROUTE,
  accessReaders,
  accessRoutes,
} from "./features/access_management";
import { AUDIT_TRAIL, auditTrailRoutes } from "./features/audit_trail";
import {
  AUTHORISATIONS_ROUTE,
  LEVELS_ROUTE,
  classificationRoutes,
} from "./features/classification_levels";
import {
  FILE_POLICIES_ROUTE,
  QUARANTINE_ROUTE,
  fileReaders,
  fileRoutes,
} from "./features/file_controls";
import { FRAPPE_LINKS_ROUTE, frappeLinkRoutes } from "./features/frappe_links";
import {
  MY_DATA_ROUTE,
  REQUESTS_ROUTE,
  requestReaders,
  requestRoutes,
} from "./features/data_subject_requests";
import { CLIENTS_ROUTE, clientReaders, clientRoutes } from "./features/integration_clients";
import { PARTIES_ROUTE, partyReaders, partyRoutes } from "./features/party_directory";
import {
  PLATFORM_SETTINGS_ROUTE,
  platformSettingsRoutes,
  settingsReaders,
} from "./features/platform_settings";
import {
  LEGAL_HOLDS_ROUTE,
  RETENTION_CLASSES_ROUTE,
  recordsEditors,
  recordsRoutes,
} from "./features/records_management";
import {
  IDENTIFIER_TYPES_ROUTE,
  PARTY_TYPES_ROUTE,
  referenceListRoutes,
} from "./features/reference_lists";
import { INCIDENTS_ROUTE, incidentEditors, incidentRoutes } from "./features/security_incidents";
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
const access: NavItem[] = [
  {
    label: "tcf_governance.nav.accounts",
    icon: "manage_accounts",
    to: ACCOUNTS_ROUTE,
    roles: accessReaders,
  },
  {
    label: "tcf_governance.nav.assignable_roles",
    icon: "lock_person",
    to: ASSIGNABLE_ROUTE,
    roles: accessReaders,
  },
];
const classification: NavItem[] = [
  { label: "tcf_governance.nav.levels", icon: "stacks", to: LEVELS_ROUTE, roles: security },
  {
    label: "tcf_governance.nav.authorisations",
    icon: "verified_user",
    to: AUTHORISATIONS_ROUTE,
    roles: security,
  },
];
const files: NavItem[] = [
  {
    label: "tcf_governance.nav.file_policies",
    icon: "folder_managed",
    to: FILE_POLICIES_ROUTE,
    roles: fileReaders,
  },
  {
    label: "tcf_governance.nav.quarantine",
    icon: "bug_report",
    to: QUARANTINE_ROUTE,
    roles: fileReaders,
  },
];
const privacy: NavItem[] = [
  {
    label: "tcf_governance.nav.requests",
    icon: "privacy_tip",
    to: REQUESTS_ROUTE,
    roles: requestReaders,
  },
];
// The user's own data, for everyone who opens the app (no role of its own):
// last, so it is never the home page.
// TODO(core): an account-menu extension point, so that "My data" is also in
// the account menu for everyone signed in, governance roles or not.
const myData: NavItem = {
  label: "tcf_governance.nav.my_data",
  icon: "account_circle",
  to: MY_DATA_ROUTE,
};
const incidents: NavItem[] = [
  {
    label: "tcf_governance.nav.incidents",
    icon: "report",
    to: INCIDENTS_ROUTE,
    roles: [...incidentEditors, roles.AUDITOR],
  },
];
const records: NavItem[] = [
  {
    label: "tcf_governance.nav.retention_classes",
    icon: "auto_delete",
    to: RETENTION_CLASSES_ROUTE,
    roles: [...recordsEditors, roles.AUDITOR],
  },
  {
    label: "tcf_governance.nav.legal_holds",
    icon: "gavel",
    to: LEGAL_HOLDS_ROUTE,
    roles: [...recordsEditors, roles.AUDITOR],
  },
];
const parties: NavItem[] = [
  {
    label: "tcf_governance.nav.parties",
    icon: "corporate_fare",
    to: PARTIES_ROUTE,
    roles: partyReaders,
  },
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
const integrations: NavItem[] = [
  {
    label: "tcf_governance.nav.integration_clients",
    icon: "hub",
    to: CLIENTS_ROUTE,
    roles: clientReaders,
  },
];
const platform: NavItem[] = [
  {
    label: "tcf_governance.nav.platform_settings",
    icon: "tune",
    to: PLATFORM_SETTINGS_ROUTE,
    roles: settingsReaders,
  },
  {
    label: "tcf_governance.nav.frappe",
    icon: "settings",
    to: FRAPPE_LINKS_ROUTE,
    roles: [SYSTEM_MANAGER],
  },
];

/** The first entry, in navigation order, that the user's roles open. */
export function homeRoute(userRoles: readonly string[]): string {
  const entries = [
    ...audit,
    ...access,
    ...classification,
    ...files,
    ...privacy,
    ...incidents,
    ...records,
    ...parties,
    ...integrations,
    ...platform,
    myData,
  ];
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
  roles: [
    SYSTEM_MANAGER,
    roles.AUDITOR,
    roles.ACCESS_MANAGER,
    roles.PARTY_MANAGER,
    roles.SECURITY_MANAGER,
    roles.INTEGRATION_MANAGER,
    roles.PLATFORM_ADMINISTRATOR,
    roles.DATA_PROTECTION_OFFICER,
    roles.RECORDS_MANAGER,
  ],
  navigation: [
    { label: "tcf_governance.nav.audit", items: audit },
    { label: "tcf_governance.nav.access", items: access },
    { label: "tcf_governance.nav.classification", items: classification },
    { label: "tcf_governance.nav.files", items: files },
    { label: "tcf_governance.nav.privacy", items: [...privacy, myData] },
    { label: "tcf_governance.nav.security", items: incidents },
    { label: "tcf_governance.nav.records", items: records },
    { label: "tcf_governance.nav.parties_group", items: parties },
    { label: "tcf_governance.nav.integrations", items: integrations },
    { label: "tcf_governance.nav.platform", items: platform },
  ],
  routes: [
    home,
    ...auditTrailRoutes,
    ...accessRoutes,
    ...classificationRoutes,
    ...fileRoutes,
    ...requestRoutes,
    ...incidentRoutes,
    ...recordsRoutes,
    ...partyRoutes,
    ...referenceListRoutes,
    ...clientRoutes,
    ...platformSettingsRoutes,
    ...frappeLinkRoutes,
  ],
  recordRoutes: {},
});

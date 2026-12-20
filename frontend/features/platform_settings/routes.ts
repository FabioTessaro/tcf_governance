import type { RouteRecordRaw } from "vue-router";

import { roles } from "@shared/constants";

import { SYSTEM_MANAGER } from "../../shared/roles";

export const PLATFORM_SETTINGS_ROUTE = "governance-platform-settings";

export const settingsReaders = [
  roles.PLATFORM_ADMINISTRATOR,
  roles.SECURITY_MANAGER,
  roles.AUDITOR,
  SYSTEM_MANAGER,
];

export const platformSettingsRoutes: RouteRecordRaw[] = [
  {
    path: "platform-settings",
    name: PLATFORM_SETTINGS_ROUTE,
    component: () => import("./views/PlatformSettingsView"),
    meta: { title: "tcf_governance.platform_settings.title", roles: settingsReaders },
  },
];

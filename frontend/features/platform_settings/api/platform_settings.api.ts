// The platform settings page's methods (DOM-SET-001…004, DOM-CAP-004): the
// only code of this feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type { SettingsIn, SettingsOut } from "./platform_settings.api.types";

const method = (name: string) => `tcf_governance.platform_settings.api.${name}`;

/** Core Settings' values, the capabilities and their providers. */
export async function loadSettings(): Promise<SettingsOut> {
  return call<SettingsOut>(method("settings"));
}

export async function saveSettings(data: SettingsIn): Promise<SettingsOut> {
  return call<SettingsOut>(method("save"), { ...data }, { write: true });
}

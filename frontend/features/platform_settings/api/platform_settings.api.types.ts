// GENERATED — do not edit; source: tcf_governance/platform_settings/schemas.py; generator: tcf_core.sdk.schemas_export

export interface CapabilityChoice {
  capability: string;
  app: string;
}

/** A capability and the installed apps that provide it; the fallback serves when none is */
export interface CapabilityOption {
  capability: string;
  providers: string[];
}

/** Core Settings' values the Platform Administrator keeps. */
export interface SettingsIn {
  portal_name?: string;
  capability_providers?: CapabilityChoice[];
  rate_limit_default: number;
  rate_limit_write: number;
  rate_limit_expensive: number;
  rate_limit_guest: number;
  session_minutes_system_users: number;
  session_minutes_website_users: number;
}

export interface SettingsOut {
  portal_name?: string;
  capability_providers?: CapabilityChoice[];
  rate_limit_default: number;
  rate_limit_write: number;
  rate_limit_expensive: number;
  rate_limit_guest: number;
  session_minutes_system_users: number;
  session_minutes_website_users: number;
  capabilities: CapabilityOption[];
  can_edit: boolean;
}

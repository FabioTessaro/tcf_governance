// GENERATED — do not edit; source: tcf_governance/integration_clients/schemas.py; generator: tcf_core.sdk.schemas_export

/** A new client, or the new values of one; the name and the party never change. */
export interface ClientIn {
  client_name: string;
  enabled?: boolean;
  party: string;
  rate_limit?: number;
  scopes?: string[];
  description?: null | string;
}

/** An external system that calls the integration API, for one party. */
export interface ClientOut {
  client_name: string;
  enabled: boolean;
  party: string;
  party_name?: null | string;
  service_user: string;
  rate_limit: number;
  scopes: string[];
  description?: null | string;
  has_key: boolean;
}

/** One page of integration clients. */
export interface ClientPage {
  items: ClientOut[];
  total: number;
  page: number;
}

/** A client's new key and secret: shown once, to whoever rotated them, never stored in */
export interface Credentials {
  client: string;
  api_key: string;
  api_secret: string;
}

/** A key rotation or revocation, with its reason for the audit trail. */
export interface KeyIn {
  client: string;
  reason?: null | string;
}

export interface PartyOption {
  value: string;
  label: string;
}

/** At most 20 matching active parties. */
export interface PartyOptions {
  items: PartyOption[];
}

/** Parties whose name holds the text. */
export interface PartySearch {
  text?: string;
}

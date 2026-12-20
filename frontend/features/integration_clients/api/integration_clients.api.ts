// The integration clients page's methods (BE-API-011…013): the only code of
// this feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type {
  ClientIn,
  ClientOut,
  Credentials,
  PartyOptions,
} from "./integration_clients.api.types";

/** The list endpoint, for useTableList. */
export const CLIENTS = "tcf_governance.integration_clients.api.clients";

const method = (name: string) => `tcf_governance.integration_clients.api.${name}`;

/** At most 20 active parties whose id or name holds TEXT. */
export async function findParties(text: string): Promise<PartyOptions> {
  return call<PartyOptions>(method("parties"), { text });
}

export async function saveClient(data: ClientIn, isNew: boolean): Promise<ClientOut> {
  return call<ClientOut>(
    method(isNew ? "create_client" : "update_client"),
    { ...data },
    { write: true },
  );
}

/** A new key and secret; the secret is shown once and never again. */
export async function rotateKey(client: string, reason: string | null): Promise<Credentials> {
  return call<Credentials>(method("rotate_key"), { client, reason }, { write: true });
}

/** Take the client's key away: its calls fail until a new one is made. */
export async function revokeKey(client: string, reason: string | null): Promise<ClientOut> {
  return call<ClientOut>(method("revoke_key"), { client, reason }, { write: true });
}

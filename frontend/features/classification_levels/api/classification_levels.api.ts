// The classification page's methods (DOM-CLS-003, 005, 006): the only code
// of this feature talking to the backend (FE-STR-008).
import { call } from "@shared/frappe";

import type {
  AuthorisationIn,
  AuthorisationRef,
  LevelIn,
  LevelOptions,
  LevelOut,
  LevelPage,
  UserOptions,
} from "./classification_levels.api.types";

/** The list endpoints, for useTableList. */
export const LEVELS = "tcf_governance.classification_levels.api.levels";
export const AUTHORISATIONS = "tcf_governance.classification_levels.api.authorisations";

const method = (name: string) => `tcf_governance.classification_levels.api.${name}`;

export async function saveLevel(data: LevelIn, isNew: boolean): Promise<LevelOut> {
  return call<LevelOut>(
    method(isNew ? "create_level" : "update_level"),
    { ...data },
    { write: true },
  );
}

/** The storage classes and retention classes a level's form offers. */
export async function levelOptions(): Promise<LevelOptions> {
  return call<LevelOptions>(method("level_options"));
}

/** Every level, by rank (a scheme has a handful). */
export async function allLevels(): Promise<LevelOut[]> {
  return (await call<LevelPage>(LEVELS, { rows: 500 })).items;
}

/** At most 20 accounts whose id or name holds TEXT. */
export async function findUsers(text: string): Promise<UserOptions> {
  return call<UserOptions>(method("users"), { text });
}

export async function grant(data: AuthorisationIn): Promise<AuthorisationRef> {
  return call<AuthorisationRef>(method("grant"), { ...data }, { write: true });
}

/** End an authorisation today (one not started yet is removed). */
export async function revoke(name: string): Promise<void> {
  await call(method("revoke"), { name }, { write: true });
}

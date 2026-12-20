// The app's English strings, for render()'s MESSAGES: the app's own plus every
// feature's (guide 401).
import { mergeLocales } from "@shared/i18n";

import audit from "../../features/audit_trail/locales/en.json";
import classification from "../../features/classification_levels/locales/en.json";
import frappe from "../../features/frappe_links/locales/en.json";
import references from "../../features/reference_lists/locales/en.json";
import app from "../../locales/en.json";

export const messages = mergeLocales(app, audit, classification, frappe, references);

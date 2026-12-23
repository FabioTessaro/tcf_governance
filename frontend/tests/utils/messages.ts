// The app's English strings, for render()'s MESSAGES: the app's own, every
// feature's and the app's error messages (guide 401, FE-I18N-006).
import { mergeLocales } from "@shared/i18n";

import access from "../../features/access_management/locales/en.json";
import audit from "../../features/audit_trail/locales/en.json";
import classification from "../../features/classification_levels/locales/en.json";
import requests from "../../features/data_subject_requests/locales/en.json";
import files from "../../features/file_controls/locales/en.json";
import frappe from "../../features/frappe_links/locales/en.json";
import clients from "../../features/integration_clients/locales/en.json";
import parties from "../../features/party_directory/locales/en.json";
import platform from "../../features/platform_settings/locales/en.json";
import records from "../../features/records_management/locales/en.json";
import references from "../../features/reference_lists/locales/en.json";
import incidents from "../../features/security_incidents/locales/en.json";
import { errorMessages } from "../../generated/error-messages";
import app from "../../locales/en.json";

export const messages = mergeLocales(
  app,
  errorMessages.en ?? {},
  audit,
  access,
  classification,
  files,
  frappe,
  clients,
  parties,
  platform,
  references,
  requests,
  incidents,
  records,
);

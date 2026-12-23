# Conformance

This repository **targets** Platform Architecture Guide 2.6.0
(`FND-CONF-001`). It switches to "Conforms to" when the list of open rules
below is empty and CI passes (`FND-CONF-006`); until then it stays out of
`platform.lock` (`FND-CONF-005`).

## Open rules

| Rule | What is missing | Closes when |
|---|---|---|
| BE-API-032 | `just api-diff` compares `contracts.json` with the last release tag, but stays inactive until a release tag holds it (ADR 0001) | The first release tag |
| SEC-PRIV-004 | My data is reached only inside the Governance app, so a person with no governance role has no screen to ask for their data (the endpoints already serve everyone signed in) | Core's account menu gains an extension point and My data is listed there (TODO(core) in `manifest.ts` and `hooks.py`) |

## Implemented

| Rule | Where |
|---|---|
| DEL-REPO-004 | README, `SECURITY.md`, `justfile`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `docs/adr/`, lockfiles, `renovate.json` |
| DEL-CI-002, DEL-TOOL-003 | `ci.yml` calls the platform's `ci-app.yml` at `platform_ref`; `just sync-config` / `just check-config` |
| BE-STR-001, 003, 004 | `modules.txt`, `hooks.py` (wiring only), `tcf_governance_shared/` |
| SYS-DEP-004, BE-SDK-001 | import-linter contracts in `pyproject.toml` (`just lint`) |
| CT-REG-003, SYS-DEP-001, 002 | `hooks.py` (`portal_apps`, `required_apps`, `core_sdk_version`), `frontend/manifest.ts` |
| CT-REG-*, FE-SHELL-002 | `hooks.py` `portal_apps` roles (System Manager, Auditor, Access Manager, Party Manager, Security Manager, Integration Manager, Platform Administrator, Data Protection Officer, Records Manager; never All); `frontend/manifest.ts` navigation and route roles, each sidebar entry shown to exactly the roles its page admits (`manifest.test.ts`, `governance.spec.ts`); the home opens the first page the user's roles reach, My data last |
| CT-GEN-001, CT-ERR-008, BE-I18N-002 | `access_management/errors.py`, `integration_clients/errors.py`: the app's own codes, generated into `frontend/generated/` (merged by the portal) and translated in `locale/*.po` |
| SEC-BASE-010 | `access_management/`: accounts (review and CSV export, audited), internal accounts created with a set-password link, enabled and disabled, the assignable roles granted (Access Manager; never their own account, a service account or one holding another role); Governance Settings' assignable list (System Manager) |
| DOM-PTY-001…005 | `party_directory/`: parties with types and identifiers; members added (existing external account or invited by email) and ended, never deleted while they ran (Party Manager edits, Auditor reads) |
| BE-API-011…013, SEC-OBS-005 | `integration_clients/`: clients with their party (fixed), scopes and rate limit, each with its own service account; keys rotated (secret shown once) and revoked through core's sdk, audited (Integration Manager edits, Auditor reads) |
| BE-FILE-006 | `file_controls/`: every app's file policies as declared and as tightened; the Security Manager tightens one (never looser) or resets it; the quarantine (Auditor reads) |
| DOM-SET-001…004, DOM-CAP-004 | `platform_settings/`: Core Settings' portal name, capability providers (only apps that provide them), rate limits and session lifetimes (Platform Administrator edits; Security Manager and Auditor read) |
| SEC-AUD-011, SEC-AUD-006 | `audit_trail/` (events, CSV export over POST, itself audited; the last chain check) and its page |
| DOM-PTY-011 | `reference_lists/` party and identifier types (Party Manager edits, Auditor reads) |
| DOM-CLS-003, 005, 006 | `classification_levels/` levels with storage classes, authorisations granted and revoked (Security Manager edits, Auditor reads) |
| SEC-PRIV-004 | `data_subject_requests/`: requests from any channel (Data Protection Officer) or the person's own (My data, signed in, so verified); the one-month deadline, paused only while asking the requester to prove who they are, extended once with the requester told; reminders at 20 and 25 days; records located through core's sdk, exemptions per record (Art. 17(3)) and files chosen for an erasure; export (PDF or JSON, background job, shared with the person once answered, removed after 30 days), erasure, rectification per record, restriction and its lifting with notice (Art. 18(3)); answer, close (recipients told, Art. 19), reject, withdraw; the timeline; kept three years from closure (retention class `data-subject-request`) |
| SEC-PRIV-007 | The Auditor reads requests masked (no requester, subject or free text) and never an export (`permissions.file_permission`); the person reads only their own requests, through the My data endpoints; nobody handles their own request |
| SEC-INC-001…004 | `security_incidents/`: core's Security Incident recorded and updated by hand (Security Manager, Data Protection Officer), with its reporting deadlines and when each report was sent; the Auditor reads |
| SEC-REC-001, 004 | `records_management/`: retention classes with what uses them (doctype declarations, file policies), deleted only when unused; legal holds on a record, a doctype or a party, placed and released (Records Manager edits, Auditor reads). Disposition is core's, not built (SEC-REC-003) |
| SYS-ACC-007 | `frappe_links/`: the framework's own settings open in Desk (System Manager) |
| TST-E2E-002 | `frontend/tests/e2e/specs/governance.spec.ts` (Auditor exports, Party Manager adds a type, each role's sidebar, no role → no tile and not found), `administration.spec.ts` (Access Manager creates an account and grants a role, Integration Manager rotates a key, Security Manager tightens and resets a policy, Auditor reads clients), `privacy.spec.ts` (a Party Manager asks for a copy on My data and withdraws it, the Data Protection Officer records a letter and asks the requester, a Security Manager records an incident, a Records Manager places and releases a hold); accounts, the assignable list, an integration client and a party to hold in `tcf_governance_shared/seed.py` |
| FE-COMP-006 | `frontend/` has no tooling: the core app's toolchain checks it (`just lint`, `typecheck`, `test-unit`) |
| CMP-REG-003, CMP-TRC-003 | Guide 2.6.0, 702: app-level rows for the data-subject requests (GDPR Art. 12–22), incidents (NIS2 Art. 23, CRA Art. 14) and records (ISO 15489, 16175); this app named on the platform rows whose screens it provides |

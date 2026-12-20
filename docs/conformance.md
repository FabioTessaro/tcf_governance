# Conformance

This repository **targets** Platform Architecture Guide 2.5.0
(`FND-CONF-001`). It switches to "Conforms to" when the list of open rules
below is empty and CI passes (`FND-CONF-006`); until then it stays out of
`platform.lock` (`FND-CONF-005`).

## Open rules

| Rule | What is missing | Closes when |
|---|---|---|
| BE-API-032 | `just api-diff` compares `contracts.json` with the last release tag, but stays inactive until a release tag holds it (ADR 0001) | The first release tag |
| CT-GEN-001 | The app has no error codes of its own: the portal has no catalogue for a feature app's codes yet, so a taken code reuses `core.conflict`, worded by each form | The feature-app error catalogue is decided (open decision) |
| SEC-REC-001 | Data Subject Requests are not built, nor core's doctype retention they need | Phase 3 (privacy) |
| — | Phases 2 (access, parties, integrations, files, platform, Governance Settings) and 3 (privacy, incidents, records) of the agreed scope | Their pull requests |
| CMP-REG-003, CMP-TRC-003 | No traceability rows for the norms the app covers | The first feature covering a norm |

## Implemented

| Rule | Where |
|---|---|
| DEL-REPO-004 | README, `SECURITY.md`, `justfile`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `docs/adr/`, lockfiles, `renovate.json` |
| DEL-CI-002, DEL-TOOL-003 | `ci.yml` calls the platform's `ci-app.yml` at `platform_ref`; `just sync-config` / `just check-config` |
| BE-STR-001, 003, 004 | `modules.txt`, `hooks.py` (wiring only), `tcf_governance_shared/` |
| SYS-DEP-004, BE-SDK-001 | import-linter contracts in `pyproject.toml` (`just lint`) |
| CT-REG-003, SYS-DEP-001, 002 | `hooks.py` (`portal_apps`, `required_apps`, `core_sdk_version`), `frontend/manifest.ts` |
| CT-REG-*, FE-SHELL-002 | `hooks.py` `portal_apps` roles (System Manager, Auditor, Party Manager, Security Manager); `frontend/manifest.ts` navigation and route roles; the home opens the first page the user's roles reach |
| SEC-AUD-011, SEC-AUD-006 | `audit_trail/` (events, CSV export over POST, itself audited; the last chain check) and its page |
| DOM-PTY-011 | `reference_lists/` party and identifier types (Party Manager edits, Auditor reads) |
| DOM-CLS-003, 005, 006 | `classification_levels/` levels with storage classes, authorisations granted and revoked (Security Manager edits, Auditor reads) |
| SYS-ACC-007 | `frappe_links/`: the framework's own settings open in Desk (System Manager) |
| TST-E2E-002 | `frontend/tests/e2e/specs/governance.spec.ts` (Auditor exports, Party Manager adds a type, no role → not found); accounts in `tcf_governance_shared/seed.py` |
| FE-COMP-006 | `frontend/` has no tooling: the core app's toolchain checks it (`just lint`, `typecheck`, `test-unit`) |

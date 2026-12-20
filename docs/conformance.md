# Conformance

This repository **targets** Platform Architecture Guide 2.5.0
(`FND-CONF-001`). It switches to "Conforms to" when the list of open rules
below is empty and CI passes (`FND-CONF-006`); until then it stays out of
`platform.lock` (`FND-CONF-005`).

## Open rules

| Rule | What is missing | Closes when |
|---|---|---|
| BE-API-032 | `just api-diff` compares `contracts.json` with the last release tag, but stays inactive until a release tag holds it (ADR 0001) | The first release tag |
| CT-REG-* | The launcher entry has no roles: nobody sees the app | The first feature defines its roles (`interface/roles.py`) |
| TST-E2E-002 | No end-to-end spec | The first journey exists |
| CMP-REG-003, CMP-TRC-003 | No traceability rows for the norms the app covers | The first feature covering a norm |

## Implemented

| Rule | Where |
|---|---|
| DEL-REPO-004 | README, `SECURITY.md`, `justfile`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `docs/adr/`, lockfiles, `renovate.json` |
| DEL-CI-002, DEL-TOOL-003 | `ci.yml` calls the platform's `ci-app.yml` at `platform_ref`; `just sync-config` / `just check-config` |
| BE-STR-001, 003, 004 | `modules.txt`, `hooks.py` (wiring only), `tcf_governance_shared/` |
| SYS-DEP-004, BE-SDK-001 | import-linter contracts in `pyproject.toml` (`just lint`) |
| CT-REG-003, SYS-DEP-001, 002 | `hooks.py` (`portal_apps`, `required_apps`, `core_sdk_version`), `frontend/manifest.ts` |
| FE-COMP-006 | `frontend/` has no tooling: the core app's toolchain checks it (`just lint`, `typecheck`, `test-unit`) |

# tcf_governance

Targets Platform Architecture Guide 2.5.0.

Administration and audit screens for the platform: audit trail, access, privacy, security incidents, classification, records, integrations and platform settings.

`tcf_governance` is a **feature app** of the platform (guide chapter 11).
It requires `tcf_core` (the core app) and imports from it only
`tcf_core.sdk` (backend) and the portal sdk and shared code (frontend).

| Path | Holds |
|---|---|
| `tcf_governance/hooks.py` | Frappe wiring only (BE-STR-003) |
| `tcf_governance/modules.txt` | One Frappe module per feature, plus `Tcf Governance Shared` (BE-STR-001) |
| `tcf_governance/tcf_governance_shared/` | Code shared by two or more features (BE-STR-004) |
| `tcf_governance/interface/` | The backend surface other apps may import (BE-INT-001) |
| `frontend/` | The app's portal frontend: `manifest.ts`, one slice per feature under `features/`; built, linted and tested by the core app's toolchain (FE-COMP-006) |
| `docs/` | `conformance.md` and the ADRs of this repository |

## Working on it

The checkout lives in `frappe-bench/apps/tcf_governance` of the development
environment. Recipes run in the development container (ADR 0002):

```bash
just                       # list the recipes
just setup                 # platform checkout, dependencies, hook environments
just ci                    # what CI runs on every pull request
just test-backend          # Frappe tests on the minimal test site
```


Shared tool configuration (`ruff.toml`, `mypy.ini`, `.pre-commit-config.yaml`,
…) comes from the platform repository at the commit pinned in the `justfile`:
change it there, then `just sync-config` (DEL-TOOL-003).

## Conformance

This repository targets the guide; the rules that do not hold yet are listed in
[`docs/conformance.md`](docs/conformance.md). It switches to "Conforms to" when
that list is empty and CI passes (FND-CONF-006). Until then it is not added to
`platform.lock` (FND-CONF-005).

## Licence

AGPL-3.0 — see `LICENSE`.

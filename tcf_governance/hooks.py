"""Frappe hooks of tcf_governance: wiring only, no logic (BE-STR-003)."""

app_name = "tcf_governance"
app_title = "Governance"
app_publisher = "FabioTessaro"
app_description = "Administration and audit screens for the platform: audit trail, access, privacy, security incidents, classification, records, integrations and platform settings."
app_email = ""
app_license = "AGPL-3.0-only"

# Hard dependencies (SYS-DEP-001): the core app first. Justify any other one in
# the README (SYS-DEP-010).
required_apps = ["tcf_core"]

# Core sdk versions this app supports (SYS-DEP-002).
core_sdk_version = ">=0.2,<0.3"

# Launcher entry (CT-REG-*): the id equals the id of frontend/manifest.ts
# (CT-REG-003). No role sees the app until roles are added.
portal_apps = [
    {
        "id": "tcf_governance",
        "title": "tcf_governance.app.title",
        "icon": "apps",
        "route": "/tcf-governance",
        "roles": [],
    },
]

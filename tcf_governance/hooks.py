"""Frappe hooks of tcf_governance: wiring only, no logic (BE-STR-003)."""

app_name = "tcf_governance"
app_title = "Governance"
app_publisher = "FabioTessaro"
app_description = (
    "Administration and audit screens for the platform: audit trail, access, privacy, "
    "security incidents, classification, records, integrations and platform settings."
)
app_email = ""
app_license = "AGPL-3.0-only"

# Hard dependencies (SYS-DEP-001): the core app first. Justify any other one in
# the README (SYS-DEP-010).
required_apps = ["tcf_core"]

# Core sdk versions this app supports (SYS-DEP-002).
core_sdk_version = ">=0.4,<0.5"

# Launcher entry (CT-REG-*): the id equals the id of frontend/manifest.ts
# (CT-REG-003). The roles of the pages built so far, and System Manager (SYS-APP-010).
portal_apps = [
    {
        "id": "tcf_governance",
        "title": "tcf_governance.app.title",
        "icon": "admin_panel_settings",
        "route": "/governance",
        "roles": [
            "System Manager",
            "Auditor",
            "Access Manager",
            "Party Manager",
            "Security Manager",
            "Integration Manager",
            "Platform Administrator",
            "Data Protection Officer",
            "Records Manager",
            # Not "All": only the governance roles open the app. Everyone else's "My data"
            # (SEC-PRIV-004) moves to the account menu.
            # TODO(core): an account-menu extension point for "My data".
        ],
    },
]

# Install: the retention class of data-subject exports (patches do not run on a new site).
after_install = ["tcf_governance.data_subject_requests.patches.install_export_class.execute"]

# The Auditor never reads a data-subject export; the person it is about reads it once it is
# shared with them, when the answer is sent (SEC-PRIV-004, 007).
has_permission = {
    "File": "tcf_governance.data_subject_requests.permissions.file_permission",
}

# Data-subject requests: reminders at 20 and 25 days, exports removed a month after the
# response (GDPR Art. 12(3), SEC-PRIV-004).
scheduler_events = {"daily": ["tcf_governance.data_subject_requests.jobs.daily"]}

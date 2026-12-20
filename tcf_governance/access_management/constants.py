"""Access management (SEC-BASE-010): what the Access Manager may never touch, and the
declarations the platform's contract tests read."""

from tcf_core.sdk.roles import ACCESS_MANAGER

from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

# Never assignable from the portal: the roles that manage access themselves, and Frappe's
# automatic roles.
NEVER_ASSIGNABLE = frozenset({SYSTEM_MANAGER, ACCESS_MANAGER, "Administrator", "Guest", "All"})
# Frappe's automatic roles: given by the account's kind, never shown or chosen.
AUTOMATIC_ROLES = frozenset({"All", "Guest", "Desk User"})
# Accounts nobody manages here.
STANDARD_ACCOUNTS = frozenset({"Administrator", "Guest"})
# The desk role an internal account gets, so Frappe keeps it a System User.
INTERNAL_ROLE = "Desk User"

# Audit (SEC-AUD-002): a change of the settings is configuration.
CONFIGURATION_DOCTYPES = frozenset({"Governance Settings"})

# Personal data (SEC-PRIV-001): roles only.
NO_PERSONAL_DATA = frozenset({"Governance Settings", "Governance Assignable Role"})

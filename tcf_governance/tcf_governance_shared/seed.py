"""Synthetic accounts for the governance end-to-end specs (BE-DATA-005, TST-DATA-002).

Test sites only (`allow_tests`). One account per governance role the specs act as,
with the e2e password the specs sign in with (core's E2E_PASSWORD default, or the
E2E_PASSWORD the run sets); the role an Access Manager may grant; a party and its
integration client for the key rotation. Running it again resets them, so every run
starts the same (TST-DATA-004). Core's seed makes the accounts with no governance role.
"""

from __future__ import annotations

import frappe
from frappe.utils.password import update_password
from tcf_core.sdk import roles
from tcf_core.sdk.testing import make_integration_client, make_member, make_party, make_user

# Synthetic, test sites only; the specs default to the same value.
E2E_PASSWORD = "Tolerance-Lathe-42-Granite"  # noqa: S105  # gitleaks:allow (synthetic, test sites only)

ACCOUNTS = {
    "e2e.auditor@example.com": (roles.AUDITOR,),
    "e2e.partymanager@example.com": (roles.PARTY_MANAGER,),
    "e2e.accessmanager@example.com": (roles.ACCESS_MANAGER,),
    "e2e.integrationmanager@example.com": (roles.INTEGRATION_MANAGER,),
    "e2e.securitymanager@example.com": (roles.SECURITY_MANAGER,),
    "e2e.platformadmin@example.com": (roles.PLATFORM_ADMINISTRATOR,),
    "e2e.dpo@example.com": (roles.DATA_PROTECTION_OFFICER,),
    "e2e.recordsmanager@example.com": (roles.RECORDS_MANAGER,),
}
# What the Access Manager's spec grants (Governance Settings' list).
ASSIGNABLE = (roles.PARTY_MANAGER,)
PARTNER = "E2E Integration Partner"
# The party a Records Manager's spec places a hold on.
HELD = "E2E Held Supplier"
CLIENT = "E2E ERP"
SERVICE_USER = "e2e.erp@example.com"

# Desktop and mobile projects keep their own sessions of the same accounts.
SESSIONS = 20


def seed() -> None:
    if not frappe.conf.get("allow_tests"):
        return
    for email, granted in ACCOUNTS.items():
        make_user(email, roles=granted, first_name="E2E")
        frappe.db.set_value(
            "User",
            email,
            {"enabled": 1, "language": "en", "simultaneous_sessions": SESSIONS},
            update_modified=False,
        )
        update_password(email, E2E_PASSWORD)
    _assignable()
    _client()
    if not frappe.db.exists("Party", {"party_name": HELD}):
        make_party(HELD)


def _assignable() -> None:
    doc = frappe.get_doc("Governance Settings")
    doc.set("assignable_roles", [{"role": role} for role in ASSIGNABLE])
    # perm-bypass: test-site fixture, saved as the system.
    doc.save(ignore_permissions=True)


def _client() -> None:
    if frappe.db.exists("Integration Client", CLIENT):
        return
    party = frappe.db.get_value("Party", {"party_name": PARTNER}) or make_party(PARTNER)
    if not frappe.db.exists("Party Member", {"user": SERVICE_USER, "party": party}):
        make_member(SERVICE_USER, party)
    make_integration_client(CLIENT, party=party, service_user=SERVICE_USER, scopes=["orders:read"])

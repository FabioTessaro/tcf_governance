"""Synthetic accounts for the governance end-to-end specs (BE-DATA-005, TST-DATA-002).

Test sites only (`allow_tests`). One account per governance role the specs act as,
with the e2e password the specs sign in with (core's E2E_PASSWORD default, or the
E2E_PASSWORD the run sets). Running it again resets them, so every run starts the
same (TST-DATA-004). Core's seed makes the accounts with no governance role.
"""

from __future__ import annotations

import frappe
from frappe.utils.password import update_password
from tcf_core.sdk import roles
from tcf_core.sdk.testing import make_user

# Synthetic, test sites only; the specs default to the same value.
E2E_PASSWORD = "Tolerance-Lathe-42-Granite"  # noqa: S105  # gitleaks:allow (synthetic, test sites only)

ACCOUNTS = {
    "e2e.auditor@example.com": (roles.AUDITOR,),
    "e2e.partymanager@example.com": (roles.PARTY_MANAGER,),
}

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

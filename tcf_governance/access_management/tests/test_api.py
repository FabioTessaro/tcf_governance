"""The accounts page's API (SEC-BASE-010, FE-SHELL-010)."""

from __future__ import annotations

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import ACCESS_MANAGER, AUDITOR, PARTY_MANAGER, SECURITY_MANAGER
from tcf_core.sdk.testing import make_user

from tcf_governance.access_management import api
from tcf_governance.interface.settings import settings
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-am@example.com"
READER = "t-gov-am-auditor@example.com"
STAFF = "t-gov-am-staff@example.com"
ADMIN = "t-gov-am-sysman@example.com"


def assignable(*roles: str) -> None:
    doc = frappe.get_single("Governance Settings")
    doc.set("assignable_roles", [{"role": role} for role in roles])
    doc.save(ignore_permissions=True)
    settings.clear()


def roles_of(user: str) -> set[str]:
    return set(frappe.get_roles(user))


class TestAccessApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[ACCESS_MANAGER])
        make_user(READER, roles=[AUDITOR])
        make_user(STAFF, first_name="Stella")
        make_user(ADMIN, roles=["System Manager"])
        assignable(PARTY_MANAGER, AUDITOR)

    def test_sec_base_010_the_review_lists_accounts_with_what_the_reader_may_change(self) -> None:
        with self.set_user(MANAGER):
            page = api.accounts(
                filters={"user": {"conditions": [{"operator": "startsWith", "value": "t-gov-am"}]}},
                rows=50,
            )
        rows = {row["user"]: row for row in page["items"]}
        self.assertTrue(rows[STAFF]["manageable"])
        self.assertFalse(rows[MANAGER]["manageable"])  # their own
        self.assertFalse(rows[ADMIN]["manageable"])  # System Manager: protected
        self.assertNotIn("Desk User", rows[STAFF]["roles"])

    def test_sec_base_010_an_unknown_filter_is_refused(self) -> None:
        with self.set_user(MANAGER):
            response = api.accounts(filters={"api_key": {"values": ["x"]}})
        self.assertEqual(error_code(response), "core.validation_failed")

    def test_sec_base_010_the_auditor_reads_but_does_not_change(self) -> None:
        with self.set_user(READER):
            self.assertTrue(api.accounts(rows=5)["items"])
            response = api.set_enabled(user=STAFF, enabled=False)
        self.assertEqual(error_code(response), "core.forbidden")

    def test_sec_base_010_grant_and_revoke_assignable_roles_only(self) -> None:
        # A refused call rolls the request back: each test ends with its refusal.
        with self.set_user(MANAGER):
            granted = api.set_roles(user=STAFF, roles=[PARTY_MANAGER])
            revoked = api.set_roles(user=STAFF, roles=[])
            refused = api.set_roles(user=STAFF, roles=[SECURITY_MANAGER])
        self.assertEqual(granted["roles"], [PARTY_MANAGER])
        self.assertEqual(revoked["roles"], [])
        self.assertEqual(error_code(refused), "tcf_governance.access.role_not_assignable")

    def test_sec_base_010_a_role_outside_the_list_stays(self) -> None:
        frappe.get_doc("User", STAFF).add_roles(SECURITY_MANAGER)
        with self.set_user(ADMIN):
            changed = api.set_roles(user=STAFF, roles=[AUDITOR])
        self.assertEqual(set(changed["roles"]), {SECURITY_MANAGER, AUDITOR})

    def test_sec_base_010_one_s_own_account_is_refused(self) -> None:
        with self.set_user(MANAGER):
            own = api.set_enabled(user=MANAGER, enabled=False)
        self.assertEqual(error_code(own), "tcf_governance.access.own_account")

    def test_sec_base_010_an_account_with_a_role_outside_the_list_is_refused(self) -> None:
        with self.set_user(MANAGER):
            protected = api.set_enabled(user=ADMIN, enabled=False)
        self.assertEqual(error_code(protected), "tcf_governance.access.protected_account")

    def test_sec_base_010_disable_then_enable_an_account(self) -> None:
        with self.set_user(MANAGER):
            off = api.set_enabled(user=STAFF, enabled=False)
            on = api.set_enabled(user=STAFF, enabled=True)
        self.assertEqual((off["enabled"], on["enabled"]), (False, True))
        events = frappe.get_all(
            "Audit Event", filters={"ref_name": STAFF, "event": ["in", ["enabled", "disabled"]]}
        )
        self.assertGreaterEqual(len(events), 2)  # core's user events (SEC-AUD-001)

    def test_fe_shell_010_a_new_account_gets_the_portal_s_link(self) -> None:
        with self.set_user(MANAGER), patch("tcf_core.sdk.access.send_set_password_link") as sent:
            made = api.create_account(
                email="T-Gov-New@Example.com", first_name="Nora", roles=[AUDITOR]
            )
            taken = api.create_account(email="t-gov-new@example.com", first_name="Nora")
        self.assertEqual(made["user"], "t-gov-new@example.com")
        self.assertEqual(made["user_type"], "System User")
        self.assertEqual(made["roles"], [AUDITOR])
        sent.assert_called_once_with("t-gov-new@example.com")
        self.assertEqual(error_code(taken), "tcf_governance.access.account_exists")

    def test_sec_base_010_the_review_export_is_audited(self) -> None:
        with self.set_user(READER):
            exported = api.export_review(sort=[{"field": "user"}])
        self.assertTrue(exported["content"].startswith("user,full_name"))
        self.assertIn(STAFF, exported["content"])
        self.assertTrue(
            frappe.db.exists("Audit Event", {"event": "access_review_exported", "user": READER})
        )

    def test_sec_base_010_only_a_system_manager_edits_the_list_never_with_admin_roles(self) -> None:
        with self.set_user(ADMIN):
            saved = api.save_assignable(roles=[AUDITOR, PARTY_MANAGER, AUDITOR])
            options = api.role_options()
            never = api.save_assignable(roles=[ACCESS_MANAGER])
        self.assertEqual(saved["roles"], [AUDITOR, PARTY_MANAGER])
        self.assertNotIn("System Manager", options["roles"])
        self.assertEqual(error_code(never), "tcf_governance.access.role_never_assignable")

    def test_sec_base_010_an_access_manager_does_not_edit_the_list(self) -> None:
        with self.set_user(MANAGER):
            refused = api.save_assignable(roles=[AUDITOR])
        self.assertEqual(error_code(refused), "core.forbidden")

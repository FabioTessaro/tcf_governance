"""The integration clients page's API (BE-API-011…013, SEC-OBS-005, SYS-APP-010)."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, INTEGRATION_MANAGER
from tcf_core.sdk.testing import make_party, make_user

from tcf_governance.integration_clients import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-ic@example.com"
READER = "t-gov-ic-auditor@example.com"


class TestIntegrationClientsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[INTEGRATION_MANAGER])
        make_user(READER, roles=[AUDITOR])
        self.party = make_party("T Gov Ic Logistica")

    def tearDown(self) -> None:
        # The class shares one transaction: each test starts without the last one's clients.
        frappe.db.rollback()

    def _create(self, name: str = "T Gov Ic ERP") -> Any:
        with self.set_user(MANAGER):
            return api.create_client(
                client_name=name,
                party=self.party,
                rate_limit=120,
                scopes=["orders:read", "orders:read"],
            )

    def test_be_api_011_a_new_client_gets_a_service_account_of_its_party(self) -> None:
        made = self._create()
        self.assertEqual(made["party"], self.party)
        self.assertEqual(made["scopes"], ["orders:read"])
        self.assertFalse(made["has_key"])
        self.assertEqual(
            frappe.db.get_value("User", made["service_user"], "user_type"), "Website User"
        )
        self.assertTrue(
            frappe.db.exists("Party Member", {"user": made["service_user"], "party": self.party})
        )

    def test_be_api_012_a_manager_changes_scopes_and_limit_but_not_the_party(self) -> None:
        self._create()
        with self.set_user(MANAGER):
            changed = api.update_client(
                client_name="T Gov Ic ERP",
                party=self.party,
                rate_limit=60,
                scopes=["orders:write"],
                enabled=False,
            )
            self.assertEqual(
                (changed["rate_limit"], changed["scopes"], changed["enabled"]),
                (60, ["orders:write"], False),
            )
            other = make_party("T Gov Ic Altro")
            refused = api.update_client(client_name="T Gov Ic ERP", party=other, scopes=[])
        self.assertEqual(error_code(refused), "tcf_governance.integrations.party_fixed")

    def test_be_api_011_a_bad_scope_is_refused(self) -> None:
        with self.set_user(MANAGER):
            refused = api.create_client(
                client_name="T Gov Ic Bad", party=self.party, scopes=["Orders"]
            )
        self.assertEqual(error_code(refused), "core.integration.scope_invalid")

    def test_be_api_011_a_name_in_use_is_refused(self) -> None:
        self._create()
        refused = self._create()
        self.assertEqual(error_code(refused), "tcf_governance.integrations.client_exists")

    def test_sec_obs_005_a_rotated_secret_is_shown_once_then_revoked(self) -> None:
        self._create()
        with self.set_user(MANAGER):
            made = api.rotate_key(client="T Gov Ic ERP", reason="first key")
            listed = api.clients()
            revoked = api.revoke_key(client="T Gov Ic ERP", reason="leaked")
        self.assertTrue(made["api_key"] and made["api_secret"])
        row = next(r for r in listed["items"] if r["client_name"] == "T Gov Ic ERP")
        self.assertTrue(row["has_key"])
        self.assertNotIn("api_secret", row)
        self.assertFalse(revoked["has_key"])

    def test_sys_app_010_the_auditor_reads_but_does_not_change(self) -> None:
        self._create()
        with self.set_user(READER):
            page = api.clients()
            self.assertIn("T Gov Ic ERP", [r["client_name"] for r in page["items"]])
            refused = api.rotate_key(client="T Gov Ic ERP")
        self.assertEqual(error_code(refused), "core.forbidden")

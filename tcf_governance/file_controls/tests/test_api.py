"""The file controls page's API (BE-FILE-006, SYS-APP-010)."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, PLATFORM_ADMINISTRATOR, SECURITY_MANAGER
from tcf_core.sdk.testing import make_user

from tcf_governance.file_controls import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-fc@example.com"
READER = "t-gov-fc-auditor@example.com"
ADMIN = "t-gov-fc-admin@example.com"
DEFAULT = "tcf_core.files:*"


class TestFileControlsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[SECURITY_MANAGER])
        make_user(READER, roles=[AUDITOR])
        make_user(ADMIN, roles=[PLATFORM_ADMINISTRATOR])

    def tearDown(self) -> None:
        # Core Settings is one document: each test starts from the site's.
        frappe.db.rollback()
        frappe.clear_cache()

    def _default(self) -> Any:
        with self.set_user(READER):
            listed = api.policies()
        return next(row for row in listed["items"] if row["id"] == DEFAULT)

    def test_be_file_006_a_security_manager_tightens_then_resets_a_policy(self) -> None:
        declared = self._default()["declared"]
        with self.set_user(MANAGER):
            tight = api.tighten(
                policy=DEFAULT, max_size=declared["max_size"] // 2, antivirus="required"
            )
            self.assertTrue(tight["tightened"])
            self.assertEqual(tight["effective"]["max_size"], declared["max_size"] // 2)
            self.assertEqual(tight["effective"]["antivirus"], "required")
            reset = api.tighten(policy=DEFAULT)
        self.assertFalse(reset["tightened"])
        self.assertEqual(reset["effective"], declared)

    def test_be_file_006_a_looser_value_is_refused(self) -> None:
        declared = self._default()["declared"]
        with self.set_user(MANAGER):
            refused = api.tighten(policy=DEFAULT, max_size=declared["max_size"] * 2)
        self.assertEqual(error_code(refused), "core.files.policy_loosened")

    def test_be_file_006_an_unknown_policy_is_refused(self) -> None:
        with self.set_user(MANAGER):
            refused = api.tighten(policy="t_gov.nothing:*", max_size=10)
        self.assertEqual(error_code(refused), "core.files.policy_unknown")

    def test_sys_app_010_the_auditor_reads_the_quarantine_but_does_not_tighten(self) -> None:
        with self.set_user(READER):
            page = api.quarantine()
            self.assertIn("items", page)
            refused = api.tighten(policy=DEFAULT, max_size=10)
        self.assertEqual(error_code(refused), "core.forbidden")

    def test_sys_app_010_a_platform_administrator_cannot_tighten(self) -> None:
        with self.set_user(ADMIN):
            refused = api.tighten(policy=DEFAULT, max_size=10)
        self.assertEqual(error_code(refused), "core.forbidden")

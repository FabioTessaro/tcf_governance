"""The security incidents page's API (guide 309, SEC-INC-001…004, SYS-APP-010)."""

from __future__ import annotations

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, DATA_PROTECTION_OFFICER, SECURITY_MANAGER
from tcf_core.sdk.testing import make_user

from tcf_governance.security_incidents import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-inc-manager@example.com"
OFFICER = "t-gov-inc-dpo@example.com"
READER = "t-gov-inc-auditor@example.com"


class TestIncidentsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[SECURITY_MANAGER])
        make_user(OFFICER, roles=[DATA_PROTECTION_OFFICER])
        make_user(READER, roles=[AUDITOR])

    def tearDown(self) -> None:
        frappe.db.rollback()

    def test_sec_inc_001_the_security_manager_records_an_incident(self) -> None:
        with self.set_user(MANAGER):
            made = api.save_incident(title="T Phishing", severity="High")
            self.assertEqual(made["status"], "Open")
            self.assertTrue(made["can_edit"])
            page = api.incidents(rows=50)
        self.assertIn(made["name"], [r["name"] for r in page["items"]])
        # Severity High: the NIS2 early warning is due (core sets the milestones).
        self.assertTrue(any(m["key"] == "early_warning_due" for m in made["milestones"]))

    def test_sec_inc_004_the_officer_records_the_notification_of_a_breach(self) -> None:
        with self.set_user(MANAGER):
            made = api.save_incident(title="T Leak", personal_data_involved=True)
        with self.set_user(OFFICER):
            changed = api.save_incident(
                name=made["name"],
                title="T Leak",
                personal_data_involved=True,
                authority_notified_on="2026-12-20 10:00:00",
            )
        breach = next(m for m in changed["milestones"] if m["key"] == "breach_notification_due")
        self.assertIsNotNone(breach["done_on"])

    def test_sys_app_010_the_auditor_reads_but_does_not_record(self) -> None:
        with self.set_user(MANAGER):
            made = api.save_incident(title="T Read only")
        with self.set_user(READER):
            self.assertFalse(api.incident(name=made["name"])["can_edit"])
            refused = api.save_incident(title="T Refused")
        self.assertEqual(error_code(refused), "core.forbidden")

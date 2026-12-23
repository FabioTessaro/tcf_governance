"""The records pages' API (guide 304, SEC-REC-001, 004, SYS-APP-010)."""

from __future__ import annotations

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, RECORDS_MANAGER
from tcf_core.sdk.testing import make_party, make_user

from tcf_governance.records_management import api, service
from tcf_governance.records_management.errors import RecordsPageErrors
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-rec-manager@example.com"
READER = "t-gov-rec-auditor@example.com"


class TestRecordsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[RECORDS_MANAGER])
        make_user(READER, roles=[AUDITOR])

    def tearDown(self) -> None:
        frappe.db.rollback()

    def test_sec_rec_001_classes_show_what_uses_them(self) -> None:
        with self.set_user(READER):
            page = api.retention_classes(rows=100)
        found = {c["code"]: c for c in page["items"]}
        self.assertIn("Security Incident", found["security-incident"]["used_by"])
        self.assertFalse(found["security-incident"]["can_delete"])
        self.assertFalse(found["core-default"]["can_delete"])

    def test_sec_rec_001_the_records_manager_keeps_classes(self) -> None:
        with self.set_user(MANAGER):
            made = api.save_retention_class(
                new=True,
                code="t-gov-contracts",
                label="Contracts",
                retention_period=10,
                period_unit="years",
                trigger="closure",
                disposition="review",
            )
            self.assertTrue(made["can_delete"])
            changed = api.save_retention_class(
                code="t-gov-contracts",
                label="Contracts",
                retention_period=12,
                period_unit="years",
                trigger="closure",
                disposition="review",
            )
            self.assertEqual(changed["retention_period"], 12)
            page = api.delete_retention_class(code="t-gov-contracts")
        self.assertNotIn("t-gov-contracts", [c["code"] for c in page["items"]])

    def test_sec_rec_001_a_class_in_use_is_not_deleted(self) -> None:
        frappe.set_user(MANAGER)
        try:
            with self.assertRaises(Exception) as caught:
                service.delete_class("security-incident")
            self.assertEqual(caught.exception.code, RecordsPageErrors.CLASS_IN_USE)
        finally:
            frappe.set_user("Administrator")

    def test_sec_rec_004_a_hold_is_placed_and_released(self) -> None:
        party = make_party("T Gov Held Supplier")
        with self.set_user(MANAGER):
            found = api.hold_parties(text="Held Supplier")["items"]
            self.assertIn(party, [option["value"] for option in found])
            made = api.save_legal_hold(
                title="T Dispute", scope_type="Party", party=party, reason="Litigation"
            )
            self.assertEqual(
                (made["status"], made["party_name"]), ("Active", "T Gov Held Supplier")
            )
            released = api.release_legal_hold(name=made["name"])
        self.assertEqual(released["status"], "Released")
        self.assertEqual(released["released_by"], MANAGER)

    def test_sys_app_010_the_auditor_reads_but_does_not_change(self) -> None:
        with self.set_user(READER):
            refused = api.save_legal_hold(title="T", scope_type="Party", party="x", reason="r")
        self.assertEqual(error_code(refused), "core.forbidden")

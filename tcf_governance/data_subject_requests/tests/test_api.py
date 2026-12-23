"""The data-subject requests API (SEC-PRIV-004, SEC-PRIV-007, SYS-APP-010)."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, DATA_PROTECTION_OFFICER
from tcf_core.sdk.testing import make_user

from tcf_governance.data_subject_requests import api, permissions
from tcf_governance.tcf_governance_shared.testing import error_code

DPO = "t-gov-dsr-api-dpo@example.com"
READER = "t-gov-dsr-api-auditor@example.com"
PERSON = "t-gov-dsr-api-person@example.com"


class TestRequestsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(DPO, roles=[DATA_PROTECTION_OFFICER])
        make_user(READER, roles=[AUDITOR])
        make_user(PERSON, website_user=True)

    def tearDown(self) -> None:
        frappe.db.rollback()

    def _create(self) -> dict[str, Any]:
        with self.set_user(DPO):
            made: dict[str, Any] = api.create_request(
                request_type="Erasure",
                channel="Letter",
                subject_kind="user",
                user=PERSON,
                requester_name="T Api Person",
                details="Erase me",
            )
        return made

    def test_sec_priv_004_the_officer_records_a_request(self) -> None:
        made = self._create()
        self.assertEqual(made["status"], "Received")
        self.assertIn("verify_identity", made["actions"])
        with self.set_user(DPO):
            page = api.requests(rows=20)
        self.assertIn(made["name"], [r["name"] for r in page["items"]])

    def test_sec_priv_004_the_auditor_reads_without_who_asks(self) -> None:
        made = self._create()
        with self.set_user(READER):
            out = api.request(name=made["name"])
            page = api.requests(rows=20)
        self.assertTrue(out["masked"])
        self.assertIsNone(out["requester_name"])
        row = next(r for r in page["items"] if r["name"] == made["name"])
        self.assertIsNone(row["requester_name"])

    def test_sec_priv_004_a_person_asks_and_follows_their_own_requests(self) -> None:
        with self.set_user(PERSON):
            made = api.create_my_request(request_type="Access", details="Everything")
            mine = api.my_requests()
        self.assertEqual(made["status"], "In review")
        self.assertEqual([r["name"] for r in mine["items"]], [made["name"]])

    def test_sec_priv_007_the_auditor_never_downloads_an_export(self) -> None:
        made = self._create()
        file = frappe._dict(
            attached_to_doctype="Data Subject Request", attached_to_name=made["name"]
        )
        self.assertFalse(permissions.file_permission(file, "read", READER))
        self.assertTrue(permissions.file_permission(file, "read", DPO))
        self.assertTrue(permissions.file_permission(file, "read", PERSON))
        self.assertFalse(permissions.file_permission(file, "write", PERSON))

    def test_sys_app_010_only_handlers_record_requests(self) -> None:
        with self.set_user(READER):
            refused = api.create_request(
                request_type="Access",
                channel="Email",
                subject_kind="none",
                requester_name="T Nobody",
            )
        self.assertEqual(error_code(refused), "core.forbidden")

"""The audit trail page's API (SEC-AUD-011, SEC-AUD-006)."""

from __future__ import annotations

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk import audit
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER
from tcf_core.sdk.testing import make_user

from tcf_governance.audit_trail import api
from tcf_governance.tcf_governance_shared.testing import error_code

AUDITOR_USER = "t-gov-auditor@example.com"
OTHER_USER = "t-gov-party-manager@example.com"


class TestAuditTrailApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(AUDITOR_USER, roles=[AUDITOR])
        make_user(OTHER_USER, roles=[PARTY_MANAGER])
        audit.audit("t_gov_marker", category="security", data={"note": "governance test"})

    def test_sec_aud_011_an_auditor_reads_the_trail_filtered(self) -> None:
        with self.set_user(AUDITOR_USER):
            page = api.events(rows=5, filters={"event": {"values": ["t_gov_marker"]}})
        self.assertGreaterEqual(page["total"], 1)
        self.assertEqual({row["event"] for row in page["items"]}, {"t_gov_marker"})
        self.assertLessEqual(len(page["items"]), 5)

    def test_sec_aud_011_newest_first_by_default(self) -> None:
        with self.set_user(AUDITOR_USER):
            items = api.events(rows=3)["items"]
        seqs = [row["seq"] for row in items]
        self.assertEqual(seqs, sorted(seqs, reverse=True))

    def test_sec_aud_011_roles_without_the_trail_are_refused(self) -> None:
        with self.set_user(OTHER_USER):
            self.assertEqual(error_code(api.events()), "core.forbidden")
            self.assertEqual(error_code(api.verification()), "core.forbidden")

    def test_sec_aud_011_the_export_is_csv_and_is_itself_audited(self) -> None:
        with self.set_user(AUDITOR_USER):
            out = api.export(filters={"event": {"values": ["t_gov_marker"]}})
        self.assertTrue(out["filename"].endswith(".csv"))
        lines = out["content"].splitlines()
        self.assertTrue(lines[0].startswith("name,timestamp,event"))
        self.assertTrue(all("t_gov_marker" in line for line in lines[1:]))
        exported = frappe.get_all(
            "Audit Event",
            filters={"event": "audit_exported", "user": AUDITOR_USER},
            limit=1,
        )
        self.assertTrue(exported)

    def test_sec_aud_006_the_last_chain_check(self) -> None:
        with self.set_user(AUDITOR_USER):
            check = api.verification()
        self.assertIn("checked", check)
        if check["checked"]:
            self.assertIsNotNone(check["intact"])

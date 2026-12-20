"""The party reference lists page's API (DOM-PTY-011)."""

from __future__ import annotations

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER
from tcf_core.sdk.testing import make_identifier_type, make_party_type, make_user

from tcf_governance.reference_lists import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-pm@example.com"
READER = "t-gov-ref-auditor@example.com"


class TestReferenceListsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[PARTY_MANAGER])
        make_user(READER, roles=[AUDITOR])
        make_party_type("t_gov_existing", label="T existing")
        make_identifier_type("t_gov_ident", label="T ident")

    def test_dom_pty_011_a_party_manager_adds_and_edits_a_party_type(self) -> None:
        with self.set_user(MANAGER):
            made = api.create_party_type(code="t_gov_new", label="T new")
            self.assertEqual((made["code"], made["is_active"]), ("t_gov_new", True))
            changed = api.update_party_type(code="t_gov_new", label="T renamed", is_active=False)
        self.assertEqual((changed["label"], changed["is_active"]), ("T renamed", False))
        self.assertEqual(frappe.db.get_value("Party Type", "t_gov_new", "is_active"), 0)

    def test_dom_pty_011_a_taken_code_is_a_conflict(self) -> None:
        with self.set_user(MANAGER):
            response = api.create_party_type(code="t_gov_existing", label="Again")
        self.assertEqual(error_code(response), "core.conflict")

    def test_dom_pty_011_updating_an_unknown_type_is_not_found(self) -> None:
        with self.set_user(MANAGER):
            response = api.update_identifier_type(code="t_gov_missing", label="X")
        self.assertEqual(error_code(response), "core.not_found")

    def test_dom_pty_011_identifier_types_with_their_pattern(self) -> None:
        with self.set_user(MANAGER):
            changed = api.update_identifier_type(
                code="t_gov_ident", label="T ident", validation_pattern="^[0-9]{11}$"
            )
            page = api.identifier_types(filters={"code": {"values": ["t_gov_ident"]}})
        self.assertEqual(changed["validation_pattern"], "^[0-9]{11}$")
        self.assertEqual(page["items"][0]["validation_pattern"], "^[0-9]{11}$")

    def test_sec_aud_011_the_auditor_reads_and_edits_nothing(self) -> None:
        with self.set_user(READER):
            page = api.party_types(filters={"code": {"values": ["t_gov_existing"]}})
            self.assertEqual(page["total"], 1)
            response = api.create_party_type(code="t_gov_auditor", label="No")
        self.assertEqual(error_code(response), "core.forbidden")

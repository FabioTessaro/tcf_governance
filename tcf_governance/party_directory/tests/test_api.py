"""The party directory's API (DOM-PTY-001…011, SYS-APP-010)."""

from __future__ import annotations

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER
from tcf_core.sdk.testing import make_member, make_party, make_party_type, make_user

from tcf_governance.party_directory import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-pd@example.com"
READER = "t-gov-pd-auditor@example.com"
STAFF = "t-gov-pd-staff@example.com"
TYPE = "t_gov_supplier"


class TestPartyDirectoryApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[PARTY_MANAGER])
        make_user(READER, roles=[AUDITOR])
        make_user(STAFF)
        make_party_type(TYPE)
        self.party = make_party("T Gov Fonderia", types=[TYPE])

    def test_dom_pty_011_the_directory_lists_parties_with_their_types(self) -> None:
        with self.set_user(READER):
            page = api.parties(
                filters={
                    "party_name": {
                        "conditions": [{"operator": "equals", "value": "T Gov Fonderia"}]
                    }
                }
            )
        self.assertEqual(page["total"], 1)
        self.assertEqual(page["items"][0]["types"], [TYPE])

    def test_dom_pty_001_a_party_manager_adds_and_edits_a_party(self) -> None:
        with self.set_user(MANAGER):
            options = api.options()
            made = api.save_party(
                party_name="T Gov Acciaierie",
                kind="Organisation",
                classification=options["classifications"][0]["value"],
                roles=[{"party_type": TYPE}],
            )
            changed = api.save_party(
                name=made["name"],
                party_name="T Gov Acciaierie S.p.A.",
                kind="Organisation",
                status="Inactive",
                classification=made["classification"],
                roles=[],
            )
        self.assertTrue(made["name"].startswith("PTY-"))
        self.assertEqual([r["party_type"] for r in made["roles"]], [TYPE])
        self.assertEqual(
            (changed["party_name"], changed["status"]), ("T Gov Acciaierie S.p.A.", "Inactive")
        )
        self.assertEqual(changed["roles"], [])

    def test_dom_pty_003_an_existing_external_account_joins_then_leaves(self) -> None:
        make_member("t-gov-pd-old@example.com", self.party, valid_from=add_days(today(), -30))
        make_user("t-gov-pd-ext@example.com", website_user=True)
        with self.set_user(MANAGER):
            joined = api.add_member(
                party=self.party, user="t-gov-pd-ext@example.com", member_role="Buyer"
            )
            new = next(m for m in joined["members"] if m["user"] == "t-gov-pd-ext@example.com")
            old = next(m for m in joined["members"] if m["user"] == "t-gov-pd-old@example.com")
            api.end_member(name=old["name"])
            ended = api.end_member(name=new["name"])
        members = {m["user"]: m for m in ended["members"]}
        self.assertTrue(new["active"])
        # Running: ended yesterday, kept. From today: never ran, removed.
        self.assertEqual(members["t-gov-pd-old@example.com"]["valid_to"], add_days(today(), -1))
        self.assertFalse(members["t-gov-pd-old@example.com"]["active"])
        self.assertNotIn("t-gov-pd-ext@example.com", members)

    def test_fe_shell_010_an_invited_person_gets_an_external_account_and_the_link(self) -> None:
        with self.set_user(MANAGER), patch("tcf_core.sdk.access.send_set_password_link") as sent:
            joined = api.add_member(
                party=self.party, email="T-Gov-Invite@Example.com", first_name="Ivo"
            )
        sent.assert_called_once_with("t-gov-invite@example.com")
        self.assertEqual(
            frappe.db.get_value("User", "t-gov-invite@example.com", "user_type"), "Website User"
        )
        self.assertEqual(joined["members"][0]["user"], "t-gov-invite@example.com")

    def test_sec_mod_003_an_internal_account_cannot_join(self) -> None:
        with self.set_user(MANAGER):
            response = api.add_member(party=self.party, user=STAFF)
        self.assertEqual(error_code(response), "core.party.member_not_external")

    def test_dom_pty_003_a_member_joins_once(self) -> None:
        make_member("t-gov-pd-twice@example.com", self.party)
        with self.set_user(MANAGER):
            response = api.add_member(party=self.party, user="t-gov-pd-twice@example.com")
        self.assertEqual(error_code(response), "core.party.member_duplicate")

    def test_dom_pty_003_an_invitation_needs_an_email_and_a_name(self) -> None:
        with self.set_user(MANAGER):
            response = api.add_member(party=self.party, email="t-gov-pd-x@example.com")
        self.assertEqual(error_code(response), "core.validation_failed")

    def test_sec_aud_011_the_auditor_reads_but_does_not_change(self) -> None:
        with self.set_user(READER):
            read = api.party(name=self.party)
            response = api.end_member(name="nope")
        self.assertEqual(read["name"], self.party)
        self.assertEqual(error_code(response), "core.forbidden")

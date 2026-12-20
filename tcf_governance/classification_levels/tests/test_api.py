"""The classification page's API (DOM-CLS-003, 005, 006)."""

from __future__ import annotations

from datetime import timedelta

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, today
from tcf_core.sdk import classification
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER, SECURITY_MANAGER
from tcf_core.sdk.testing import make_authorisation, make_classification_level, make_user

from tcf_governance.classification_levels import api
from tcf_governance.tcf_governance_shared.testing import error_code

MANAGER = "t-gov-sm@example.com"
READER = "t-gov-cls-auditor@example.com"
OTHER = "t-gov-cls-pm@example.com"
GRANTEE = "t-gov-grantee@example.com"
LEVEL = "t_gov_secret"


class TestClassificationApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(MANAGER, roles=[SECURITY_MANAGER])
        make_user(READER, roles=[AUDITOR])
        make_user(OTHER, roles=[PARTY_MANAGER])
        make_user(GRANTEE, first_name="Grace")
        make_classification_level(LEVEL, rank=900, requires_authorisation=1)

    def test_dom_cls_006_a_security_manager_adds_and_edits_a_level(self) -> None:
        with self.set_user(MANAGER):
            options = api.level_options()
            store = options["storage_classes"][0]
            made = api.create_level(
                code="t_gov_level", label="T level", rank=850, allowed_storage_classes=[store]
            )
            changed = api.update_level(
                code="t_gov_level", label="T level", rank=860, audit_reads=True
            )
        self.assertEqual(made["allowed_storage_classes"], [store])
        self.assertEqual((changed["rank"], changed["audit_reads"]), (860, True))
        self.assertEqual(changed["allowed_storage_classes"], [])

    def test_dom_cls_005_an_unknown_storage_class_is_refused(self) -> None:
        with self.set_user(MANAGER):
            response = api.create_level(
                code="t_gov_bad", label="Bad", rank=870, allowed_storage_classes=["nowhere"]
            )
        self.assertEqual(error_code(response), "core.files.class_unknown")

    def test_dom_cls_003_grant_then_revoke_a_running_authorisation(self) -> None:
        start = add_days(today(), -10)
        with self.set_user(MANAGER):
            ref = api.grant(
                user=GRANTEE, classification_level=LEVEL, reason="Project X", valid_from=start
            )
        classification.forget_grants()
        self.assertTrue(classification.is_authorised(LEVEL, GRANTEE))
        with self.set_user(MANAGER):
            page = api.authorisations(filters={"user": {"values": [GRANTEE]}})
            self.assertTrue(page["items"][0]["active"])
            self.assertEqual(page["items"][0]["full_name"], "Grace")
            api.revoke(name=ref["name"])
        valid_to = frappe.db.get_value("Classification Authorisation", ref["name"], "valid_to")
        self.assertEqual(getdate(valid_to), getdate(today()) - timedelta(days=1))
        classification.forget_grants()
        self.assertFalse(classification.is_authorised(LEVEL, GRANTEE))

    def test_dom_cls_003_revoking_one_not_started_deletes_it(self) -> None:
        name = make_authorisation(GRANTEE, LEVEL, valid_from=add_days(today(), 5))
        with self.set_user(MANAGER):
            api.revoke(name=name)
        self.assertFalse(frappe.db.exists("Classification Authorisation", name))

    def test_dom_cls_003_the_user_choice_finds_accounts_by_name(self) -> None:
        with self.set_user(MANAGER):
            found = api.users(text="Grace")["items"]
        self.assertIn(GRANTEE, [row["user"] for row in found])

    def test_sec_aud_011_the_auditor_reads_and_other_roles_are_refused(self) -> None:
        with self.set_user(READER):
            self.assertGreaterEqual(api.levels()["total"], 1)
            self.assertEqual(error_code(api.revoke(name="x")), "core.forbidden")
        with self.set_user(OTHER):
            self.assertEqual(error_code(api.levels()), "core.forbidden")

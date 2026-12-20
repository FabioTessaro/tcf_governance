"""The platform settings page's API (DOM-SET-001…004, DOM-CAP-004, SYS-APP-010)."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.tests import IntegrationTestCase
from tcf_core.sdk.roles import AUDITOR, PLATFORM_ADMINISTRATOR
from tcf_core.sdk.testing import make_user

from tcf_governance.platform_settings import api
from tcf_governance.tcf_governance_shared.testing import error_code

ADMIN = "t-gov-ps@example.com"
READER = "t-gov-ps-auditor@example.com"


class TestPlatformSettingsApi(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        make_user(ADMIN, roles=[PLATFORM_ADMINISTRATOR])
        make_user(READER, roles=[AUDITOR])

    def tearDown(self) -> None:
        frappe.db.rollback()
        frappe.clear_cache()

    def _values(self, current: dict[str, Any]) -> dict[str, Any]:
        keep = set(current) - {"capabilities", "can_edit"}
        return {key: value for key, value in current.items() if key in keep}

    def test_dom_set_004_a_platform_administrator_renames_the_portal(self) -> None:
        with self.set_user(ADMIN):
            current = api.settings()
            self.assertTrue(current["can_edit"])
            saved = api.save(
                **{**self._values(current), "portal_name": "T Gov Portal", "rate_limit_write": 77}
            )
        self.assertEqual((saved["portal_name"], saved["rate_limit_write"]), ("T Gov Portal", 77))

    def test_dom_cap_004_a_provider_must_be_an_app_that_provides_it(self) -> None:
        with self.set_user(ADMIN):
            current = api.settings()
            capability = current["capabilities"][0]["capability"]
            refused = api.save(
                **{
                    **self._values(current),
                    "capability_providers": [{"capability": capability, "app": "t_gov_none"}],
                }
            )
        self.assertEqual(error_code(refused), "core.validation_failed")

    def test_sys_app_010_the_auditor_reads_but_does_not_save(self) -> None:
        with self.set_user(READER):
            current = api.settings()
            self.assertFalse(current["can_edit"])
            refused = api.save(**self._values(current))
        self.assertEqual(error_code(refused), "core.forbidden")

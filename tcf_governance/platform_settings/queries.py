"""Reads of the platform settings page, with the reader's permissions on Core Settings."""

from __future__ import annotations

import frappe
from tcf_core.sdk import capabilities

from tcf_governance.platform_settings.constants import CORE_SETTINGS
from tcf_governance.platform_settings.schemas import CapabilityChoice, CapabilityOption, SettingsOut

FIELDS = (
    "rate_limit_default",
    "rate_limit_write",
    "rate_limit_expensive",
    "rate_limit_guest",
    "session_minutes_system_users",
    "session_minutes_website_users",
)


def options() -> list[CapabilityOption]:
    return [
        CapabilityOption(capability=name, providers=sorted(capabilities.providers(name)))
        for name in sorted(capabilities.defined())
    ]


def read() -> SettingsOut:
    doc = frappe.get_doc(CORE_SETTINGS)
    doc.check_permission("read")
    return SettingsOut(
        portal_name=doc.portal_name or "",
        capability_providers=[
            CapabilityChoice(capability=row.capability, app=row.app)
            for row in doc.capability_providers
        ],
        **{field: int(doc.get(field) or 0) for field in FIELDS},
        capabilities=options(),
        can_edit=bool(frappe.has_permission(CORE_SETTINGS, "write")),
    )

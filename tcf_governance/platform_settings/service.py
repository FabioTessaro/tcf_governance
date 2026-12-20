"""Saving Core Settings' level-0 values with Frappe's permissions (Platform Administrator);
core clears its settings cache on update and its change audit records the save
(SEC-AUD-001). The tightening table (permlevel 1) is the Security Manager's: Frappe keeps it
as it is."""

from __future__ import annotations

import frappe
from tcf_core.sdk.errors import CoreErrors, FieldError, FieldErrors

from tcf_governance.platform_settings import queries
from tcf_governance.platform_settings.constants import CORE_SETTINGS
from tcf_governance.platform_settings.schemas import SettingsIn, SettingsOut


def _check_choices(data: SettingsIn) -> None:
    offered = {option.capability: set(option.providers) for option in queries.options()}
    errors: list[FieldError] = []
    seen: set[str] = set()
    for i, choice in enumerate(data.capability_providers):
        if choice.app not in offered.get(choice.capability, set()) or choice.capability in seen:
            errors.append(
                FieldError(f"capability_providers.{i}.app", FieldErrors.INVALID_CHOICE.code)
            )
        seen.add(choice.capability)
    if errors:
        raise CoreErrors.VALIDATION_FAILED(fields=errors)


def save(data: SettingsIn) -> SettingsOut:
    _check_choices(data)
    doc = frappe.get_doc(CORE_SETTINGS)
    doc.update(data.model_dump(exclude={"capability_providers"}))
    doc.set("capability_providers", [choice.model_dump() for choice in data.capability_providers])
    doc.save()
    return queries.read()

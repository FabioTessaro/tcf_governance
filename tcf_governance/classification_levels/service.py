"""Changes to the classification scheme and its authorisations. Frappe's permissions decide
who may save (Security Manager, System Manager); core's doctypes check codes, storage
classes and overlaps, and core's change audit records every save (SEC-AUD-001)."""

from __future__ import annotations

from datetime import timedelta

import frappe
from frappe.utils import getdate, today
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.classification_levels.queries import AUTHORISATION, LEVEL, level_out
from tcf_governance.classification_levels.schemas import (
    AuthorisationIn,
    LevelIn,
    LevelOut,
)


def save_level(data: LevelIn, *, new: bool) -> LevelOut:
    values = data.model_dump()
    values["allowed_storage_classes"] = "\n".join(data.allowed_storage_classes)
    for flag in ("audit_reads", "requires_authorisation", "restricted_search"):
        values[flag] = int(values[flag])
    if new:
        # A code already taken: core.conflict, which the create form words for its page.
        if frappe.db.exists(LEVEL, data.code):
            raise CoreErrors.CONFLICT()
        doc = frappe.get_doc({"doctype": LEVEL, **values}).insert()
    else:
        if not frappe.db.exists(LEVEL, data.code):
            raise CoreErrors.NOT_FOUND()
        doc = frappe.get_doc(LEVEL, data.code)
        doc.update({key: value for key, value in values.items() if key != "code"})
        doc.save()
    return level_out(doc.as_dict())


def grant(data: AuthorisationIn) -> str:
    values = data.model_dump(exclude_none=True)
    return str(frappe.get_doc({"doctype": AUTHORISATION, **values}).insert().name)


def revoke(name: str) -> None:
    """End an authorisation today: one that has not started yet is deleted, a running one
    ends yesterday, so it no longer holds today; an ended one is left as it is."""
    if not frappe.db.exists(AUTHORISATION, name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(AUTHORISATION, name)
    on = getdate(today())
    if getdate(doc.valid_from) >= on:
        doc.delete()
        return
    if doc.valid_to and getdate(doc.valid_to) < on:
        return
    doc.valid_to = on - timedelta(days=1)
    doc.save()

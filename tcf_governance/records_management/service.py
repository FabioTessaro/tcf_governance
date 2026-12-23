"""Commands of the records pages (guide 304), with the Records Manager's own permissions:
retention classes and legal holds. Both are configuration, audited by core (SEC-AUD-001)."""

from __future__ import annotations

import frappe
from frappe.model.document import Document
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.records_management import queries
from tcf_governance.records_management.constants import DEFAULT_CLASS, LEGAL_HOLD, RETENTION_CLASS
from tcf_governance.records_management.errors import RecordsPageErrors
from tcf_governance.records_management.schemas import LegalHoldIn, RetentionClassIn


def save_class(data: RetentionClassIn) -> Document:
    exists = frappe.db.exists(RETENTION_CLASS, data.code)
    values = data.model_dump(exclude={"new"})
    if data.new:
        if exists:
            raise RecordsPageErrors.CLASS_EXISTS()
        doc = frappe.get_doc({"doctype": RETENTION_CLASS, **values})
        doc.insert()
        return doc
    if not exists:
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(RETENTION_CLASS, data.code)
    doc.update({k: v for k, v in values.items() if k != "code"})
    doc.save()
    return doc


def delete_class(code: str) -> None:
    if not frappe.db.exists(RETENTION_CLASS, code):
        raise CoreErrors.NOT_FOUND()
    if code == DEFAULT_CLASS or queries.usage().get(code):
        raise RecordsPageErrors.CLASS_IN_USE()
    try:
        frappe.delete_doc(RETENTION_CLASS, code)
    except frappe.LinkExistsError:
        raise RecordsPageErrors.CLASS_IN_USE() from None


def save_hold(data: LegalHoldIn) -> Document:
    values = data.model_dump(exclude={"name"})
    if data.name is None:
        values["hold_owner"] = data.hold_owner or frappe.session.user
        doc = frappe.get_doc({"doctype": LEGAL_HOLD, "status": "Active", **values})
        doc.insert()
        return doc
    if not frappe.db.exists(LEGAL_HOLD, data.name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(LEGAL_HOLD, data.name)
    doc.update({k: v for k, v in values.items() if not (k == "hold_owner" and v is None)})
    doc.save()
    return doc


def release_hold(name: str) -> Document:
    """Release a hold: the records it covered may change and be disposed of again."""
    if not frappe.db.exists(LEGAL_HOLD, name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(LEGAL_HOLD, name)
    doc.status = "Released"
    doc.save()
    return doc

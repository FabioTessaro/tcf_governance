"""Who reads a data-subject request's export (SEC-PRIV-004, SEC-PRIV-007). The request itself
is read by the Data Protection Officer, System Manager and Auditor through their roles (the
doctype's permissions); the person it is about reads their own requests only through the
"My data" endpoints, and the export once it is shared with them (service.send_response)."""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk.roles import DATA_PROTECTION_OFFICER

from tcf_governance.data_subject_requests.constants import REQUEST

HANDLERS = frozenset({DATA_PROTECTION_OFFICER, "System Manager"})


def file_permission(
    doc: Any, ptype: str | None = None, user: str | None = None, debug: bool = False
) -> bool:
    """`has_permission` of File: a request's export is read by its handlers and the person it
    is about, never by the Auditor, who sees requests without their content."""
    if isinstance(doc, str) or doc is None or doc.get("attached_to_doctype") != REQUEST:
        return True
    user = user or frappe.session.user
    if HANDLERS.intersection(frappe.get_roles(user)):
        return True
    owner = frappe.db.get_value(REQUEST, doc.get("attached_to_name"), "user")
    return bool(owner and owner == user and ptype == "read")

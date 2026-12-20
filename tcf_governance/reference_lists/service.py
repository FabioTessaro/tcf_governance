"""Changes to the party reference lists. Frappe's permissions decide who may save
(Party Manager, System Manager); core's change audit records every save (SEC-AUD-001)."""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.reference_lists.queries import IDENTIFIER_TYPE, PARTY_TYPE
from tcf_governance.reference_lists.schemas import (
    IdentifierTypeIn,
    IdentifierTypeOut,
    PartyTypeIn,
    PartyTypeOut,
)


def _save(doctype: str, values: dict[str, Any], *, new: bool) -> Any:
    code = values["code"]
    if new:
        # A code already taken: core.conflict, which the create form words for its page.
        if frappe.db.exists(doctype, code):
            raise CoreErrors.CONFLICT()
        return frappe.get_doc({"doctype": doctype, **values}).insert()
    if not frappe.db.exists(doctype, code):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(doctype, code)
    doc.update({key: value for key, value in values.items() if key != "code"})
    doc.save()
    return doc


def save_party_type(data: PartyTypeIn, *, new: bool) -> PartyTypeOut:
    values = data.model_dump()
    values["is_active"] = int(data.is_active)
    doc = _save(PARTY_TYPE, values, new=new)
    return PartyTypeOut(
        code=doc.code,
        label=doc.label,
        profile_doctype=doc.profile_doctype or None,
        is_active=bool(doc.is_active),
    )


def save_identifier_type(data: IdentifierTypeIn, *, new: bool) -> IdentifierTypeOut:
    doc = _save(IDENTIFIER_TYPE, data.model_dump(), new=new)
    return IdentifierTypeOut(
        code=doc.code, label=doc.label, validation_pattern=doc.validation_pattern or None
    )

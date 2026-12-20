"""Tightening a file policy: one row of Core Settings' tightening table (BE-FILE-006).
Core's controller refuses an unknown policy or a looser value; core's change audit records
the save (SEC-AUD-001).

The Security Manager writes that table (permlevel 1) but not the rest of Core Settings, and
Frappe asks for level 0 write to save a document at all: the save checks the table's level
itself, then bypasses Frappe's document check (BE-LAY-004)."""

from __future__ import annotations

import frappe
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.file_controls import queries
from tcf_governance.file_controls.constants import CORE_SETTINGS, TIGHTENING
from tcf_governance.file_controls.schemas import PolicyRow, TighteningIn


def tighten(data: TighteningIn) -> PolicyRow:
    doc = frappe.get_doc(CORE_SETTINGS)
    if not doc.has_permlevel_access_to(TIGHTENING, permission_type="write"):
        raise CoreErrors.FORBIDDEN()
    rows = [row for row in doc.get(TIGHTENING) if row.policy != data.policy]
    doc.set(TIGHTENING, rows)
    types = sorted({t.strip() for t in data.allowed_types or [] if t.strip()})
    if data.max_size or data.antivirus or types:
        doc.append(
            TIGHTENING,
            {
                "policy": data.policy,
                "max_size": data.max_size,
                "antivirus": data.antivirus or "",
                "allowed_types": "\n".join(types) or None,
            },
        )
    # perm-bypass: checked above, the caller writes the tightening table's permlevel.
    doc.save(ignore_permissions=True)
    return queries.policy(data.policy)

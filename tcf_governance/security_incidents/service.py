"""Commands of the security incidents page (guide 309): incidents recorded and handled by
hand, with the Security Manager's or the Data Protection Officer's own permissions. Core
computes the reporting deadlines and opens the GDPR breach task (SEC-INC-004); no report is
sent from here."""

from __future__ import annotations

from datetime import datetime

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.security_incidents.constants import INCIDENT
from tcf_governance.security_incidents.schemas import IncidentIn
from tcf_governance.tcf_governance_shared.dates import local


def save(data: IncidentIn) -> Document:
    """Record a new incident, or change one."""
    values = {
        key: local(value) if isinstance(value, datetime) else value
        for key, value in data.model_dump(exclude={"name"}).items()
    }
    values["personal_data_involved"] = int(data.personal_data_involved)
    values["actively_exploited_vulnerability"] = int(data.actively_exploited_vulnerability)
    if data.name is None:
        doc = frappe.get_doc(
            {
                "doctype": INCIDENT,
                "source": "manual",
                **{k: v for k, v in values.items() if v is not None},
            }
        )
        doc.detected_at = doc.detected_at or now_datetime()
        doc.insert()
        return doc
    if not frappe.db.exists(INCIDENT, data.name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(INCIDENT, data.name)
    sent = data.model_fields_set - {"name"}
    doc.update({k: v for k, v in values.items() if k in sent})
    doc.save()
    return doc

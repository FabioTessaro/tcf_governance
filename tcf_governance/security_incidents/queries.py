"""Reads of the security incidents page, with the reader's permissions on Security Incident
(Security Manager, Data Protection Officer, Auditor)."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.utils import get_datetime, now_datetime
from tcf_core.sdk.errors import CoreErrors
from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.security_incidents.constants import INCIDENT, MILESTONES, OPEN_STATES
from tcf_governance.security_incidents.schemas import (
    IncidentOut,
    IncidentPage,
    IncidentRow,
    Milestone,
)

_MILESTONE_FIELDS = [field for pair in MILESTONES for field in pair]

INCIDENTS = ListSpec(
    doctype=INCIDENT,
    fields={
        "name": "name",
        "title": "title",
        "status": "status",
        "severity": "severity",
        "detected_at": "detected_at",
        "source": "source",
        "personal_data_involved": "personal_data_involved",
        **{f: f for f in _MILESTONE_FIELDS},
    },
    sortable={"name", "title", "status", "severity", "detected_at"},
    filterable={
        "title": TEXT_OPERATORS,
        "status": {"equals"},
        "severity": {"equals"},
        "source": {"equals"},
        "personal_data_involved": {"equals"},
    },
    default_sort=[ListSort(field="detected_at", order="desc")],
)


def milestones(values: Any) -> list[Milestone]:
    now = now_datetime()
    found = []
    for due_field, done_field in MILESTONES:
        due = values.get(due_field)
        if not due:
            continue
        done = values.get(done_field)
        found.append(
            Milestone(
                key=due_field,
                due=get_datetime(due),
                done_on=get_datetime(done) if done else None,
                overdue=not done
                and values.get("status") in OPEN_STATES
                and get_datetime(due) < now,
            )
        )
    return sorted(found, key=lambda m: m.due)


def incidents(query: ListQuery) -> IncidentPage:
    page = INCIDENTS.read(query)
    rows = []
    for row in page.items:
        pending = [m for m in milestones(row) if m.done_on is None]
        rows.append(
            IncidentRow(
                name=row["name"],
                title=row["title"],
                status=row["status"],
                severity=row["severity"],
                detected_at=row["detected_at"],
                source=row["source"],
                personal_data_involved=bool(row["personal_data_involved"]),
                next_due=pending[0].due if pending and row["status"] in OPEN_STATES else None,
                overdue=any(m.overdue for m in pending),
            )
        )
    return IncidentPage(items=rows, total=page.total, page=page.page)


def incident(name: str) -> IncidentOut:
    if not frappe.db.exists(INCIDENT, name) or not frappe.has_permission(INCIDENT, "read", name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(INCIDENT, name)
    evidence = doc.evidence
    return IncidentOut(
        name=doc.name,
        title=doc.title,
        status=doc.status,
        severity=doc.severity,
        detected_at=doc.detected_at,
        source=doc.source,
        detector_key=doc.detector_key,
        classification=doc.classification,
        affected_systems=doc.affected_systems,
        affected_data=doc.affected_data,
        personal_data_involved=bool(doc.personal_data_involved),
        breach_tasks_created=bool(doc.breach_tasks_created),
        actively_exploited_vulnerability=bool(doc.actively_exploited_vulnerability),
        description=doc.description,
        evidence=evidence if isinstance(evidence, str) or evidence is None else str(evidence),
        resolution=doc.resolution,
        corrective_measure_on=doc.corrective_measure_on,
        closed_on=doc.closed_on,
        milestones=milestones(doc),
        can_edit=bool(frappe.has_permission(INCIDENT, "write", doc)),
    )

"""Reads of data-subject requests: the list and a request for the Data Protection Officer and
the Auditor (who never sees who asks), and the signed-in person's own requests."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.utils import date_diff, getdate, today
from tcf_core.sdk import privacy
from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.data_subject_requests import service
from tcf_governance.data_subject_requests.constants import OPEN_STATES, REQUEST
from tcf_governance.data_subject_requests.permissions import HANDLERS
from tcf_governance.data_subject_requests.schemas import (
    EventOut,
    FileOut,
    MyRequest,
    MyRequests,
    RecordOut,
    RequestOut,
    RequestPage,
    RequestRow,
    SubjectOption,
    SubjectOptions,
)

REQUESTS = ListSpec(
    doctype=REQUEST,
    fields={
        "name": "name",
        "request_type": "request_type",
        "status": "status",
        "received_on": "received_on",
        "due_on": "due_on",
        "extended": "extended",
        "subject_kind": "subject_kind",
        "requester_name": "requester_name",
        "handler": "handler",
    },
    sortable={"name", "received_on", "due_on", "status", "request_type"},
    filterable={
        "name": TEXT_OPERATORS,
        "status": {"equals"},
        "request_type": {"equals"},
        "requester_name": TEXT_OPERATORS,
    },
    default_sort=[ListSort(field="received_on", order="desc")],
)


def sees_identity(user: str | None = None) -> bool:
    """Whether USER sees who asks: the handlers do, the Auditor does not."""
    return bool(HANDLERS.intersection(frappe.get_roles(user)))


def requests(query: ListQuery) -> RequestPage:
    identity = sees_identity()
    if not identity and "requester_name" in query.filters:
        query = query.model_copy(update={"filters": {}})
    # perm-bypass: a report of every request for its readers, whose role the API checked.
    page = REQUESTS.read(query, ignore_permissions=True)
    return RequestPage(
        items=[_row(row, identity) for row in page.items], total=page.total, page=page.page
    )


def _row(row: dict[str, Any], identity: bool) -> RequestRow:
    return RequestRow(
        name=row["name"],
        request_type=row["request_type"],
        status=row["status"],
        received_on=row["received_on"],
        due_on=row["due_on"],
        overdue=service.is_overdue(row),
        extended=bool(row["extended"]),
        subject_kind=row["subject_kind"],
        requester_name=row["requester_name"] if identity else None,
        handler=row["handler"] if identity else None,
    )


def request(name: str) -> RequestOut:
    doc = service.load(name)
    identity = sees_identity()
    subject = service.subject_of(doc)
    restricted = bool(subject and privacy.restriction_of(subject))
    due = getdate(doc.due_on) if doc.due_on else None
    open_ = doc.status in OPEN_STATES
    hidden = {
        "user": None,
        "party": None,
        "requester_name": None,
        "requester_email": None,
        "representative_name": None,
        "authority_evidence": None,
        "identity_note": None,
        "details": None,
        "manual_search": None,
        "response_summary": None,
    }
    personal = {key: doc.get(key) for key in hidden} if identity else hidden
    return RequestOut(
        name=doc.name,
        request_type=doc.request_type,
        status=doc.status,
        channel=doc.channel,
        received_on=doc.received_on,
        due_on=due,
        overdue=service.is_overdue(doc),
        days_left=date_diff(due, today()) if due and open_ else None,
        paused_days=int(doc.paused_days or 0),
        paused_since=doc.paused_since,
        extended=bool(doc.extended),
        extension_reason=doc.extension_reason if identity else None,
        subject_kind=doc.subject_kind,
        handler=doc.handler if identity else None,
        duplicate_of=doc.duplicate_of,
        excessive=bool(doc.excessive),
        identity_method=doc.identity_method,
        identity_verified_on=doc.identity_verified_on,
        restriction=doc.restriction,
        restricted=restricted,
        export_format=doc.export_format,
        export_ready=bool(doc.export_file),
        response_channel=doc.response_channel,
        response_sent_on=doc.response_sent_on,
        recipients_note=doc.recipients_note if identity else None,
        closed_on=doc.closed_on,
        close_reason=doc.close_reason if identity else None,
        masked=not identity,
        requester_language=doc.requester_language,
        on_behalf=bool(doc.on_behalf),
        records=[_record(r) for r in doc.records] if identity else [],
        files=[_file(f) for f in doc.files] if identity else [],
        events=[_event(e, identity) for e in doc.events],
        actions=service.actions(doc),  # type: ignore[arg-type]
        **personal,
    )


def _record(row: Any) -> RecordOut:
    return RecordOut(
        row=row.name,
        app=row.app,
        ref_doctype=row.ref_doctype,
        ref_name=row.ref_name,
        parent_doctype=row.parent_doctype,
        parent_name=row.parent_name,
        fields=[f for f in (row.fields or "").split(", ") if f],
        exemption=row.exemption,
        exemption_note=row.exemption_note,
        outcome=row.outcome,
        outcome_reason=row.outcome_reason,
        rectified_by=row.rectified_by,
        rectified_on=row.rectified_on,
    )


def _file(row: Any) -> FileOut:
    return FileOut(
        row=row.name,
        file=row.file,
        file_name=row.file_name,
        ref_doctype=row.ref_doctype,
        ref_name=row.ref_name,
        erase=bool(row.erase),
        outcome=row.outcome,
    )


def _event(row: Any, identity: bool) -> EventOut:
    return EventOut(
        on=row.on,
        event=row.event,
        by_user=row.by_user if identity else None,
        note=row.note if identity else None,
    )


def my_requests() -> MyRequests:
    """The signed-in person's own requests, newest first."""
    # perm-bypass: only the session user's own requests (GDPR Art. 12(2)).
    rows = frappe.get_all(
        REQUEST,
        filters={"user": frappe.session.user},
        fields=[
            "name",
            "request_type",
            "status",
            "received_on",
            "due_on",
            "response_sent_on",
            "export_file",
        ],
        order_by="received_on desc",
    )
    return MyRequests(
        items=[
            MyRequest(
                name=r.name,
                request_type=r.request_type,
                status=r.status,
                received_on=r.received_on,
                due_on=r.due_on,
                response_sent_on=r.response_sent_on,
                export_ready=bool(r.export_file and r.response_sent_on),
                can_withdraw=r.status in OPEN_STATES,
            )
            for r in rows
        ]
    )


SUBJECT_OPTIONS = 20


def subject_options(kind: str, text: str) -> SubjectOptions:
    """At most SUBJECT_OPTIONS accounts, or parties that are people, matching TEXT."""
    like = f"%{text.strip()}%"
    if kind == "user":
        # perm-bypass: the officer looks for whose data a request is about, any account.
        rows = frappe.get_all(
            "User",
            filters={"name": ["not in", list(frappe.STANDARD_USERS)]},
            or_filters={"name": ["like", like], "full_name": ["like", like]},
            fields=["name", "full_name"],
            order_by="full_name asc",
            limit=SUBJECT_OPTIONS,
        )
        return SubjectOptions(
            items=[SubjectOption(value=r.name, label=r.full_name or r.name) for r in rows]
        )
    # perm-bypass: as above, parties that are people.
    rows = frappe.get_all(
        "Party",
        filters={"kind": "Person"},
        or_filters={"name": ["like", like], "party_name": ["like", like]},
        fields=["name", "party_name"],
        order_by="party_name asc",
        limit=SUBJECT_OPTIONS,
    )
    return SubjectOptions(
        items=[SubjectOption(value=r.name, label=r.party_name or r.name) for r in rows]
    )

"""Data-subject requests (SEC-PRIV-004; GDPR Art. 12–22): recorded, checked, answered.

A request moves through Received → Verifying identity ⇄ Awaiting requester → In review →
In progress → Response sent → Closed, or ends Rejected or Withdrawn. The clock runs from
receipt: one calendar month, paused only while the requester confirms who they are
(Art. 12(6)), extendable by two months if they are told within the first (Art. 12(3)).

Core does the work on the person's data (`sdk.privacy`): locate, export, erase, restrict. The
Data Protection Officer decides: which records are exempt from an erasure and why, which
attached files go, when the response leaves. Nobody handles their own request. Every change
of a request is audited as data by core; the request keeps its own timeline for the reader.
"""

from __future__ import annotations

from typing import Any

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.share import add_docshare
from frappe.translate import print_language
from frappe.utils import (
    add_days,
    add_months,
    date_diff,
    get_url,
    getdate,
    now_datetime,
    today,
)
from tcf_core.sdk import jobs, privacy
from tcf_core.sdk.audit import audit
from tcf_core.sdk.errors import CoreErrors
from tcf_core.sdk.logging import get_logger
from tcf_core.sdk.privacy import DataSubject
from tcf_core.sdk.roles import DATA_PROTECTION_OFFICER

from tcf_governance.data_subject_requests.constants import (
    ACCESS,
    AWAITING,
    CLOSED,
    DEADLINE_MONTHS,
    ERASURE,
    EXPORT_KEPT_DAYS,
    EXTENSION_MONTHS,
    IN_PROGRESS,
    IN_REVIEW,
    OPEN_STATES,
    PORTABILITY,
    RECEIVED,
    RECTIFICATION,
    REJECTED,
    REMINDER_DAYS,
    REQUEST,
    RESPONSE_SENT,
    RESTRICTION,
    SIGNED_IN,
    VERIFYING,
    WITHDRAWN,
)
from tcf_governance.data_subject_requests.errors import RequestErrors
from tcf_governance.data_subject_requests.schemas import (
    CloseIn,
    ExecuteIn,
    ExemptionIn,
    ExportLink,
    ExtendIn,
    FileChoiceIn,
    IdentityIn,
    LiftIn,
    MyRequestIn,
    NameIn,
    NoteIn,
    NotesIn,
    ReasonIn,
    RejectIn,
    RequestIn,
    ResponseIn,
    RowIn,
)
from tcf_governance.tcf_governance_shared.dates import local

_log = get_logger("tcf_governance.data_subject_requests")

# Requests whose erasure, correction or restriction the recipients of the data are told of
# (GDPR Art. 19).
RECIPIENTS_TOLD = frozenset({ERASURE, RECTIFICATION, RESTRICTION})
HANDLERS = frozenset({DATA_PROTECTION_OFFICER, "System Manager"})
MY_DATA_PATH = "/portal/governance/my-data"


# --- Loading and checks ------------------------------------------------------------------


def load(name: str) -> Document:
    if not frappe.db.exists(REQUEST, name):
        raise CoreErrors.NOT_FOUND()
    return frappe.get_doc(REQUEST, name)


def subject_of(doc: Document) -> DataSubject | None:
    if doc.subject_kind == "user" and doc.user:
        return DataSubject(kind="user", id=doc.user)
    if doc.subject_kind == "party" and doc.party:
        return DataSubject(kind="party", id=doc.party)
    return None


def is_own(doc: Document, user: str | None = None) -> bool:
    """Whether USER (default: the session's) is the person the request is about."""
    user = user or frappe.session.user
    return bool(doc.subject_kind == "user" and doc.user == user)


def _handle(name: str, *states: str) -> Document:
    """The request NAME, for an action of its handler in one of STATES (any, when none)."""
    doc = load(name)
    if is_own(doc):
        raise RequestErrors.OWN_REQUEST()
    if states and doc.status not in states:
        raise RequestErrors.WRONG_STATUS()
    return doc


def _event(doc: Document, event: str, note: str | None = None) -> None:
    doc.append(
        "events",
        {"on": now_datetime(), "event": event, "by_user": frappe.session.user, "note": note},
    )


def _save(doc: Document) -> Document:
    doc.due_on = due_on(doc)
    # perm-bypass: the API checked the reader's role; the requester has no write access.
    doc.save(ignore_permissions=True)
    return doc


# --- The clock (GDPR Art. 12(3), 12(6)) ---------------------------------------------------


def due_on(doc: Document) -> Any:
    months = DEADLINE_MONTHS + (EXTENSION_MONTHS if doc.extended else 0)
    received = getdate(doc.received_on)
    return add_days(add_months(received, months), int(doc.paused_days or 0))


def days_elapsed(doc: Document) -> int:
    """Days the clock has run: since receipt, less the days paused (and the current pause)."""
    paused = int(doc.paused_days or 0)
    if doc.paused_since:
        paused += max(date_diff(today(), getdate(doc.paused_since)), 0)
    return max(int(date_diff(today(), getdate(doc.received_on))) - paused, 0)


def is_overdue(doc: Any) -> bool:
    return bool(
        doc.get("status") in OPEN_STATES
        and doc.get("due_on")
        and getdate(doc.get("due_on")) < getdate(today())
    )


def _resume_clock(doc: Document) -> None:
    if doc.paused_since:
        doc.paused_days = int(doc.paused_days or 0) + max(
            date_diff(today(), getdate(doc.paused_since)), 0
        )
        doc.paused_since = None


# --- Recording a request -------------------------------------------------------------------


def create(data: RequestIn) -> Document:
    """Record a request received through any channel."""
    _check_subject(data.subject_kind, data.user, data.party)
    if data.on_behalf and not (
        (data.representative_name or "").strip() and (data.authority_evidence or "").strip()
    ):
        raise RequestErrors.REPRESENTATIVE_EVIDENCE()
    email = data.requester_email
    if not email and data.subject_kind == "user" and data.user and not data.on_behalf:
        email = frappe.db.get_value("User", data.user, "email")
    doc = frappe.get_doc(
        {
            "doctype": REQUEST,
            "request_type": data.request_type,
            "channel": data.channel,
            "received_on": local(data.received_on) or now_datetime(),
            "status": RECEIVED,
            "subject_kind": data.subject_kind,
            "user": data.user if data.subject_kind == "user" else None,
            "party": data.party if data.subject_kind == "party" else None,
            "requester_name": data.requester_name,
            "requester_email": email,
            "requester_language": data.requester_language or _language_of(data.user),
            "on_behalf": int(data.on_behalf),
            "representative_name": data.representative_name if data.on_behalf else None,
            "authority_evidence": data.authority_evidence if data.on_behalf else None,
            "details": data.details,
        }
    )
    if data.subject_kind == "user" and data.user != frappe.session.user:
        doc.handler = frappe.session.user
    doc.duplicate_of = _open_duplicate(doc)
    _event(doc, "received", data.channel)
    doc.due_on = due_on(doc)
    # perm-bypass: the API checked the Data Protection Officer's role.
    doc.insert(ignore_permissions=True)
    return doc


def create_mine(data: MyRequestIn) -> Document:
    """A request the signed-in person makes about their own data: who they are is known, so
    it goes straight to review."""
    user = frappe.session.user
    if frappe.db.exists(
        REQUEST,
        {"user": user, "request_type": data.request_type, "status": ["in", list(OPEN_STATES)]},
    ):
        raise RequestErrors.ALREADY_OPEN()
    account = frappe.db.get_value("User", user, ["full_name", "email"], as_dict=True)
    now = now_datetime()
    doc = frappe.get_doc(
        {
            "doctype": REQUEST,
            "request_type": data.request_type,
            "channel": "Portal",
            "received_on": now,
            "status": IN_REVIEW,
            "subject_kind": "user",
            "user": user,
            "requester_name": account.full_name or user,
            "requester_email": account.email,
            "requester_language": _language_of(user),
            "details": data.details,
            "identity_method": SIGNED_IN,
            "identity_verified_on": now,
        }
    )
    _event(doc, "received", "Portal")
    _event(doc, "identity_verified", SIGNED_IN)
    doc.due_on = due_on(doc)
    # perm-bypass: anyone may ask about their own data (GDPR Art. 12(2)).
    doc.insert(ignore_permissions=True)
    _notify_officers(doc, "new_request")
    return doc


def update_notes(data: NotesIn) -> Document:
    doc = _handle(data.name, *OPEN_STATES)
    if data.details is not None:
        doc.details = data.details
    if data.manual_search is not None:
        doc.manual_search = data.manual_search
    if data.requester_email is not None and data.requester_email != doc.requester_email:
        _event(doc, "contact_changed")  # the address itself stays out of the timeline
        doc.requester_email = data.requester_email
    return _save(doc)


def _check_subject(kind: str, user: str | None, party: str | None) -> None:
    if kind == "user":
        if not user or not frappe.db.exists("User", user):
            raise RequestErrors.SUBJECT_REQUIRED()
    elif kind == "party":
        if not party or not frappe.db.exists("Party", party):
            raise RequestErrors.SUBJECT_REQUIRED()
        if frappe.db.get_value("Party", party, "kind") != "Person":
            raise RequestErrors.NOT_A_PERSON()


def _open_duplicate(doc: Document) -> str | None:
    filters: dict[str, Any] = {
        "request_type": doc.request_type,
        "status": ["in", list(OPEN_STATES)],
    }
    if doc.subject_kind == "user" and doc.user:
        filters["user"] = doc.user
    elif doc.subject_kind == "party" and doc.party:
        filters["party"] = doc.party
    else:
        return None
    # perm-bypass: whether the same person already asked the same thing.
    found = frappe.get_all(REQUEST, filters=filters, pluck="name", limit=1)
    return found[0] if found else None


def _language_of(user: str | None) -> str | None:
    if not user:
        return None
    return frappe.db.get_value("User", user, "language") or None


# --- Identity -----------------------------------------------------------------------------


def ask_requester(data: NoteIn) -> Document:
    """Ask the requester to confirm who they are: the clock pauses (Art. 12(6))."""
    doc = _handle(data.name, RECEIVED, VERIFYING)
    doc.status = AWAITING
    doc.paused_since = now_datetime()
    _event(doc, "awaiting_requester", data.note)
    return _save(doc)


def resume(data: NoteIn) -> Document:
    """The requester answered: the clock runs again."""
    doc = _handle(data.name, AWAITING)
    _resume_clock(doc)
    doc.status = VERIFYING
    _event(doc, "requester_answered", data.note)
    return _save(doc)


def verify_identity(data: IdentityIn) -> Document:
    """Who asks is confirmed: the request is reviewed. No copy of an identity document is
    kept, only how identity was checked."""
    doc = _handle(data.name, RECEIVED, VERIFYING, AWAITING)
    _resume_clock(doc)
    doc.identity_method = data.method
    doc.identity_note = data.note
    doc.identity_verified_on = now_datetime()
    doc.status = IN_REVIEW
    _event(doc, "identity_verified", data.method)
    return _save(doc)


# --- Review -------------------------------------------------------------------------------


def locate(data: NameIn) -> Document:
    """Find the person's records across the installed apps, and the files attached to them."""
    doc = _handle(data.name, IN_REVIEW)
    subject = subject_of(doc)
    if subject is None:
        raise RequestErrors.NO_SUBJECT()
    found = privacy.locate(subject)
    doc.set(
        "records",
        [
            {
                "app": r.app,
                "ref_doctype": r.doctype,
                "ref_name": r.name,
                "parent_doctype": r.parent_doctype,
                "parent_name": r.parent,
                "fields": ", ".join(r.fields),
            }
            for r in found
        ],
    )
    doc.set(
        "files",
        [
            {
                "file": f["file"],
                "file_name": f["file_name"],
                "ref_doctype": f["doctype"],
                "ref_name": f["record"],
            }
            for f in privacy.attachments(found)
        ],
    )
    _event(doc, "records_located", f"{len(found)} / {len(doc.files)}")
    return _save(doc)


def set_exemption(data: ExemptionIn) -> Document:
    """Keep one record from the erasure, and why (Art. 17(3))."""
    doc = _handle(data.name, IN_REVIEW)
    row = _row(doc, "records", data.row)
    row.exemption = data.exemption or None
    row.exemption_note = data.note if data.exemption else None
    return _save(doc)


def choose_file(data: FileChoiceIn) -> Document:
    """Choose whether an attached file is erased: its content may hold the person's data."""
    doc = _handle(data.name, IN_REVIEW)
    _row(doc, "files", data.row).erase = int(data.erase)
    return _save(doc)


def _row(doc: Document, table: str, name: str) -> Any:
    for row in doc.get(table) or []:
        if row.name == name:
            return row
    raise CoreErrors.NOT_FOUND()


# --- Doing it -----------------------------------------------------------------------------


def execute(data: ExecuteIn) -> Document:
    """Do what was asked: an export or an erasure in the background, a restriction now; a
    correction or anything else is done by hand and recorded."""
    doc = _handle(data.name, IN_REVIEW)
    subject = subject_of(doc)
    doc.status = IN_PROGRESS
    if subject is not None and doc.request_type in (ACCESS, PORTABILITY):
        doc.export_format = data.export_format or (
            "json" if doc.request_type == PORTABILITY else "pdf"
        )
        _event(doc, "export_started", doc.export_format)
        _save(doc)
        jobs.enqueue(
            "tcf_governance.data_subject_requests.jobs.export",
            queue="long",
            job_id=f"tcf_governance:dsr:export:{doc.name}",
            name=doc.name,
        )
        return doc
    if subject is not None and doc.request_type == ERASURE:
        _event(doc, "erasure_started")
        _save(doc)
        jobs.enqueue(
            "tcf_governance.data_subject_requests.jobs.erase",
            queue="long",
            job_id=f"tcf_governance:dsr:erase:{doc.name}",
            name=doc.name,
        )
        return doc
    if subject is not None and doc.request_type == RESTRICTION:
        _restrict(doc, subject)
    _event(doc, "in_progress")
    return _save(doc)


def run_export(name: str) -> None:
    """The export job: the file is stored on the request, in the requester's language."""
    doc = load(name)
    subject = subject_of(doc)
    if subject is None or doc.export_file:
        return  # nothing to export, or done already (BE-ASYNC-004)
    with print_language(doc.requester_language or frappe.local.lang):
        ref = privacy.export_file(
            subject,
            f"{doc.name}: {doc.request_type} request",
            fmt=doc.export_format or "pdf",
            doctype=REQUEST,
            name=doc.name,
        )
    doc.export_file = ref.name
    for row in doc.records:
        row.outcome = "exported"
    _event(doc, "export_ready", ref.file_name)
    _save(doc)


def run_erasure(name: str) -> None:
    """The erasure job: exempt records and unchosen files stay; outcomes per record."""
    doc = load(name)
    subject = subject_of(doc)
    if subject is None:
        return
    exempt = {
        f"{r.parent_doctype or r.ref_doctype}/{r.parent_name or r.ref_name}": (
            f"{r.exemption}: {r.exemption_note}" if r.exemption_note else r.exemption
        )
        for r in doc.records
        if r.exemption
    }
    files = [f.file for f in doc.files if f.erase]
    results = privacy.erase(subject, f"{doc.name}: erasure request", files=files, exempt=exempt)
    # An erased account was renamed: the request's links follow, so it is read again.
    doc = load(name)
    by_record = {(r.doctype, r.name): r for r in results}
    for row in doc.records:
        found = by_record.get((row.ref_doctype, row.ref_name))
        if found is None and row.ref_doctype == "User":
            found = next((r for r in results if r.doctype == "User"), None)
        if found is not None:
            row.outcome = found.outcome
            row.outcome_reason = found.reason
    for row in doc.files:
        found = by_record.get(("File", row.file))
        row.outcome = found.outcome if found else None
    counts: dict[str, int] = {}
    for r in results:
        counts[r.outcome] = counts.get(r.outcome, 0) + 1
    summary = ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
    _event(doc, "erasure_done", summary)
    if counts.get("blocked"):
        _event(doc, "erasure_blocked")  # the officer decides how to answer
    _save(doc)


def mark_rectified(data: RowIn) -> Document:
    """A record was corrected in the app that owns it."""
    doc = _handle(data.name, IN_PROGRESS)
    row = _row(doc, "records", data.row)
    row.outcome = "rectified"
    row.rectified_by = frappe.session.user
    row.rectified_on = now_datetime()
    _event(doc, "record_rectified", f"{row.ref_doctype} {row.ref_name}")
    return _save(doc)


def restrict(data: NoteIn) -> Document:
    """Restrict processing while the accuracy of the data is checked (Art. 18(1)(a)), or as
    asked."""
    doc = _handle(data.name, IN_REVIEW, IN_PROGRESS)
    subject = subject_of(doc)
    if subject is None:
        raise RequestErrors.NO_SUBJECT()
    _restrict(doc, subject, data.note)
    return _save(doc)


def _restrict(doc: Document, subject: DataSubject, note: str | None = None) -> None:
    doc.restriction = privacy.restrict(
        subject,
        f"{doc.name}: {doc.request_type} request",
        reference_doctype=REQUEST,
        reference_name=doc.name,
    )
    for row in doc.records:
        if row.ref_doctype != REQUEST:
            row.outcome = "restricted"
    _event(doc, "processing_restricted", note)


def lift_restriction(data: LiftIn) -> Document:
    """Lift the restriction: the person is told first (Art. 18(3))."""
    doc = _handle(data.name)
    subject = subject_of(doc)
    if subject is None or not privacy.restriction_of(subject):
        raise RequestErrors.NOT_RESTRICTED()
    told_on = local(data.told_on)
    if (
        told_on is None
        and doc.requester_email
        and _send(doc, "restriction_lifted", reason=data.reason)
    ):
        told_on = now_datetime()
    privacy.lift(subject, f"{doc.name}: {data.reason}", notified_on=told_on)
    _event(doc, "restriction_lifted", data.reason)
    return _save(doc)


# --- Deadline -----------------------------------------------------------------------------


def extend(data: ExtendIn) -> Document:
    """Extend the deadline by two months, for complexity or number (Art. 12(3)): only within
    the first month, and the requester is told."""
    doc = _handle(data.name, *OPEN_STATES)
    if doc.extended:
        raise RequestErrors.ALREADY_EXTENDED()
    if getdate(today()) > getdate(add_months(getdate(doc.received_on), DEADLINE_MONTHS)):
        raise RequestErrors.EXTENSION_TOO_LATE()
    doc.extended = 1
    doc.extension_reason = data.reason
    told = data.told_on is not None
    if not told and doc.requester_email:
        told = _send(doc, "extended", reason=data.reason)
    if not told:
        raise RequestErrors.REQUESTER_NOT_TOLD()
    _event(doc, "extended", data.reason)
    return _save(doc)


def remind() -> int:
    """Daily: remind the Data Protection Officers of requests 20 and 25 days into their
    month; how many reminders were sent."""
    sent = 0
    # perm-bypass: the daily job reads every open request.
    for name in frappe.get_all(
        REQUEST, filters={"status": ["in", list(OPEN_STATES)]}, pluck="name"
    ):
        doc = load(name)
        if doc.paused_since:
            continue
        due = [d for d in REMINDER_DAYS if days_elapsed(doc) >= d]
        if len(due) <= int(doc.reminders_sent or 0):
            continue
        doc.reminders_sent = len(due)
        _event(doc, "reminder_sent", str(due[-1]))
        _notify_officers(doc, "reminder")
        _save(doc)
        sent += 1
    return sent


def remove_exports() -> int:
    """Daily: exports are removed EXPORT_KEPT_DAYS after the response (data minimisation)."""
    limit = add_days(now_datetime(), -EXPORT_KEPT_DAYS)
    removed = 0
    # perm-bypass: the daily job reads every request holding an export.
    rows = frappe.get_all(
        REQUEST,
        filters={"export_file": ["is", "set"], "response_sent_on": ["<", limit]},
        pluck="name",
    )
    for name in rows:
        doc = load(name)
        if frappe.db.exists("File", doc.export_file):
            # perm-bypass: the export belongs to the request; the job removes it.
            frappe.delete_doc("File", doc.export_file, ignore_permissions=True)
        doc.export_file = None
        _event(doc, "export_removed")
        _save(doc)
        removed += 1
    return removed


# --- Response and end ---------------------------------------------------------------------


def send_response(data: ResponseIn) -> Document:
    """The answer leaves: by e-mail with a link to the portal, or by letter. It names the
    right to complain to the supervisory authority (Art. 12(4), 77)."""
    doc = _handle(data.name, IN_PROGRESS)
    if doc.request_type in (ACCESS, PORTABILITY) and subject_of(doc) and not doc.export_file:
        raise RequestErrors.NOT_EXPORTED()
    doc.response_summary = data.summary
    doc.response_channel = data.channel
    doc.response_sent_on = now_datetime()
    doc.status = RESPONSE_SENT
    _share_export(doc)
    if data.channel in ("Email", "Portal") and doc.requester_email:
        _send(doc, "response", summary=data.summary)
    _event(doc, "response_sent", data.channel)
    return _save(doc)


def _share_export(doc: Document) -> None:
    """The person reads their export from the portal once answered: the file is shared with
    their account (Frappe's file download honours shares), never the whole request."""
    if doc.export_file and doc.user and frappe.db.exists("File", doc.export_file):
        add_docshare(
            "File", doc.export_file, doc.user, read=1, flags={"ignore_share_permission": True}
        )


def close(data: CloseIn) -> Document:
    """Close an answered request; for an erasure, correction or restriction, say who received
    the data and was told (Art. 19)."""
    doc = _handle(data.name, RESPONSE_SENT)
    if doc.request_type in RECIPIENTS_TOLD and not (data.recipients_note or "").strip():
        raise RequestErrors.RECIPIENTS_REQUIRED()
    doc.recipients_note = data.recipients_note
    doc.status = CLOSED
    doc.closed_on = now_datetime()
    _event(doc, "closed")
    return _save(doc)


def reject(data: RejectIn) -> Document:
    """Refuse a request: identity not confirmed, a duplicate, manifestly unfounded or
    excessive (Art. 12(5)). The requester is told why, and of their right to complain."""
    doc = _handle(data.name, *OPEN_STATES)
    if data.duplicate_of and not frappe.db.exists(REQUEST, data.duplicate_of):
        raise CoreErrors.NOT_FOUND()
    _resume_clock(doc)
    doc.status = REJECTED
    doc.close_reason = data.reason
    doc.duplicate_of = data.duplicate_of or doc.duplicate_of
    doc.excessive = int(data.excessive)
    doc.closed_on = now_datetime()
    if doc.requester_email:
        _send(doc, "rejected", reason=data.reason)
    _event(doc, "rejected", data.reason)
    return _save(doc)


def withdraw(data: ReasonIn) -> Document:
    """The requester withdrew the request (recorded by the officer)."""
    doc = _handle(data.name, *OPEN_STATES)
    return _withdraw(doc, data.reason)


def withdraw_mine(data: NameIn) -> Document:
    """The signed-in person withdraws their own open request."""
    doc = load(data.name)
    if not is_own(doc):
        raise CoreErrors.NOT_FOUND()
    if doc.status not in OPEN_STATES:
        raise RequestErrors.WRONG_STATUS()
    return _withdraw(doc, "Withdrawn by the requester in the portal")


def _withdraw(doc: Document, reason: str) -> Document:
    _resume_clock(doc)
    doc.status = WITHDRAWN
    doc.close_reason = reason
    doc.closed_on = now_datetime()
    _event(doc, "withdrawn", reason)
    return _save(doc)


def export_link(name: str, *, own: bool) -> ExportLink:
    """Where to download the request's export: for its handler, or (OWN) for the person it is
    about once the response is sent. Each request for it is audited as a read."""
    doc = load(name) if own else _handle(name)
    if own and (not is_own(doc) or not doc.response_sent_on):
        raise CoreErrors.NOT_FOUND()
    if not doc.export_file or not frappe.db.exists("File", doc.export_file):
        raise RequestErrors.NOT_EXPORTED()
    file = frappe.db.get_value("File", doc.export_file, ["file_url", "file_name"], as_dict=True)
    audit("data_subject_export_downloaded", doc, category="read", own=own)
    return ExportLink(url=file.file_url, file_name=file.file_name)


def actions(doc: Document, user: str | None = None) -> list[str]:
    """What USER may do with the request now (for the page's buttons)."""
    if is_own(doc, user) or not HANDLERS.intersection(frappe.get_roles(user)):
        return []
    status = doc.status
    has_subject = subject_of(doc) is not None
    found: list[str] = []
    if status in (RECEIVED, VERIFYING):
        found.append("ask_requester")
    if status == AWAITING:
        found.append("resume")
    if status in (RECEIVED, VERIFYING, AWAITING):
        found.append("verify_identity")
    if status == IN_REVIEW and has_subject:
        found.append("locate")
    if status == IN_REVIEW:
        found.append("execute")
    if status in (IN_REVIEW, IN_PROGRESS) and has_subject and not doc.restriction:
        found.append("restrict")
    if doc.restriction and has_subject and privacy.restriction_of(subject_of(doc)):  # type: ignore[arg-type]
        found.append("lift_restriction")
    if status in OPEN_STATES and not doc.extended:
        found.append("extend")
    if status == IN_PROGRESS:
        found.append("send_response")
    if status == RESPONSE_SENT:
        found.append("close")
    if status in OPEN_STATES:
        found += ["reject", "withdraw"]
    return found


# --- E-mails -----------------------------------------------------------------------------


def _send(doc: Document, kind: str, **values: Any) -> bool:
    """E-mail the requester in their language; False when it could not be queued (no
    outgoing account): the officer then tells them by other means. Their own request's
    e-mails reach them while their processing is restricted."""
    with print_language(doc.requester_language or frappe.local.lang):
        subject, message = _message(doc, kind, **values)
    with privacy.notice():
        return _queue([doc.requester_email], subject, message, doc)


def _message(doc: Document, kind: str, **values: Any) -> tuple[str, str]:
    complain = _(
        "If you are not satisfied, you may lodge a complaint with the data protection "
        "supervisory authority."
    )
    portal = get_url(MY_DATA_PATH)
    if kind == "response":
        return _("Your request {0} has been answered").format(doc.name), (
            f"<p>{values['summary']}</p><p>"
            + _("You can see your request and download your data at {0}.").format(portal)
            + f"</p><p>{complain}</p>"
        )
    if kind == "rejected":
        return _("Your request {0} cannot be granted").format(doc.name), (
            f"<p>{values['reason']}</p><p>{complain}</p>"
        )
    if kind == "extended":
        return _("Your request {0} needs more time").format(doc.name), (
            "<p>"
            + _("We will answer by {0}, because: {1}").format(due_on(doc), values["reason"])
            + "</p>"
        )
    return _("The restriction of your data will be lifted").format(), (
        "<p>"
        + _(
            "We will lift the restriction of processing of your personal data, because: {0}"
        ).format(values["reason"])
        + "</p>"
    )


def _notify_officers(doc: Document, kind: str) -> None:
    if doc.handler and not is_own(doc, doc.handler):
        recipients = [doc.handler]
    else:
        recipients = [u for u in _officers() if not is_own(doc, u)]
    if not recipients:
        return
    if kind == "reminder":
        subject = _("Request {0} is due on {1}").format(doc.name, due_on(doc))
    else:
        subject = _("New data-subject request {0}").format(doc.name)
    link = get_url(f"/portal/governance/privacy/requests/{doc.name}")
    _queue(recipients, subject, f'<p><a href="{link}">{doc.name}</a></p>', doc)


def _officers() -> list[str]:
    # perm-bypass: who holds the Data Protection Officer role, to remind them.
    holders = frappe.get_all(
        "Has Role",
        filters={"role": DATA_PROTECTION_OFFICER, "parenttype": "User"},
        pluck="parent",
    )
    return [
        u
        for u in holders
        if u not in frappe.STANDARD_USERS and frappe.db.get_value("User", u, "enabled")
    ]


def _queue(recipients: list[str], subject: str, message: str, doc: Document) -> bool:
    try:
        frappe.sendmail(
            recipients=recipients,
            subject=subject,
            message=message,
            reference_doctype=REQUEST,
            reference_name=doc.name,
        )
    except frappe.OutgoingEmailError:
        _log.warning("request_email_not_sent", request=doc.name)
        return False
    return True

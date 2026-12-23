"""API types of data-subject requests (BE-API-011, 012; SEC-PRIV-004): the Data Protection
Officer's pages, the Auditor's view without the person's identity, and the portal's
"My data" page."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii

RequestType = Literal["Access", "Portability", "Rectification", "Erasure", "Restriction", "Other"]
SubjectKind = Literal["user", "party", "none"]
Channel = Literal["Portal", "Email", "Letter", "Phone", "In person", "Other"]
IdentityMethod = Literal["Known contact details", "Document shown, not kept", "Other"]
Exemption = Literal["", "Legal retention", "Legal claims", "Third-party rights", "Legal hold"]
ResponseChannel = Literal["Portal", "Email", "Letter", "Other"]
ExportFormat = Literal["pdf", "json"]
Action = Literal[
    "ask_requester",
    "resume",
    "verify_identity",
    "locate",
    "execute",
    "restrict",
    "lift_restriction",
    "extend",
    "send_response",
    "close",
    "reject",
    "withdraw",
]


class RequestRow(BaseModel):
    """One request in the list; the requester is None for readers who may not see who asks."""

    model_config = ConfigDict(frozen=True)
    name: str
    request_type: str
    status: str
    received_on: datetime
    due_on: date | None = None
    overdue: bool
    extended: bool
    subject_kind: str
    requester_name: str | None = pii(default=None)
    handler: str | None = None


class RequestPage(ListPage[RequestRow]):
    """One page of requests."""


class RecordOut(BaseModel):
    """A record found holding the person's data, and what happened to it."""

    model_config = ConfigDict(frozen=True)
    row: str
    app: str | None = None
    ref_doctype: str
    ref_name: str
    parent_doctype: str | None = None
    parent_name: str | None = None
    fields: list[str]
    exemption: str | None = None
    exemption_note: str | None = None
    outcome: str | None = None
    outcome_reason: str | None = None
    rectified_by: str | None = None
    rectified_on: datetime | None = None


class FileOut(BaseModel):
    """A file attached to one of those records."""

    model_config = ConfigDict(frozen=True)
    row: str
    file: str
    file_name: str | None = None
    ref_doctype: str | None = None
    ref_name: str | None = None
    erase: bool
    outcome: str | None = None


class EventOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    on: datetime
    event: str
    by_user: str | None = None
    note: str | None = pii(default=None)


class RequestOut(BaseModel):
    """A request in full. MASKED: the reader may not see who asks (the Auditor): every field
    naming the person is None and the records are left out."""

    model_config = ConfigDict(frozen=True)
    name: str
    request_type: str
    status: str
    channel: str
    received_on: datetime
    due_on: date | None = None
    overdue: bool
    days_left: int | None = None
    paused_days: int
    paused_since: datetime | None = None
    extended: bool
    extension_reason: str | None = None
    subject_kind: str
    handler: str | None = None
    duplicate_of: str | None = None
    excessive: bool
    identity_method: str | None = None
    identity_verified_on: datetime | None = None
    restriction: str | None = None
    restricted: bool
    export_format: str | None = None
    export_ready: bool
    response_channel: str | None = None
    response_sent_on: datetime | None = None
    recipients_note: str | None = None
    closed_on: datetime | None = None
    close_reason: str | None = None
    masked: bool
    user: str | None = pii(default=None)
    party: str | None = pii(default=None)
    requester_name: str | None = pii(default=None)
    requester_email: str | None = pii(default=None)
    requester_language: str | None = None
    on_behalf: bool
    representative_name: str | None = pii(default=None)
    authority_evidence: str | None = pii(default=None)
    identity_note: str | None = pii(default=None)
    details: str | None = pii(default=None)
    manual_search: str | None = pii(default=None)
    response_summary: str | None = pii(default=None)
    records: list[RecordOut]
    files: list[FileOut]
    events: list[EventOut]
    actions: list[Action]  # what the reader may do now


class RequestIn(BaseModel):
    """A request the Data Protection Officer records, from any channel."""

    model_config = ConfigDict(extra="forbid")
    request_type: RequestType
    channel: Channel
    received_on: datetime | None = None  # default: now
    subject_kind: SubjectKind
    user: str | None = None
    party: str | None = None
    requester_name: str = Field(min_length=1, max_length=140)
    requester_email: str | None = Field(default=None, max_length=140)
    requester_language: str | None = None
    on_behalf: bool = False
    representative_name: str | None = Field(default=None, max_length=140)
    authority_evidence: str | None = Field(default=None, max_length=2000)
    details: str | None = Field(default=None, max_length=10_000)


class NotesIn(BaseModel):
    """What the person asks, and where their data was searched by hand."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    details: str | None = Field(default=None, max_length=10_000)
    manual_search: str | None = Field(default=None, max_length=10_000)
    requester_email: str | None = Field(default=None, max_length=140)


class NameIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)


class NoteIn(BaseModel):
    """An action with a note for the timeline."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    note: str | None = Field(default=None, max_length=2000)


class ReasonIn(BaseModel):
    """An action that needs a reason."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=2000)


class IdentityIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    method: IdentityMethod
    note: str | None = Field(default=None, max_length=2000)


class ExemptionIn(BaseModel):
    """Keep one record from the erasure, and why (GDPR Art. 17(3))."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    row: str = Field(min_length=1)
    exemption: Exemption
    note: str | None = Field(default=None, max_length=1000)


class FileChoiceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    row: str = Field(min_length=1)
    erase: bool


class RowIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    row: str = Field(min_length=1)


class ExecuteIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    export_format: ExportFormat | None = None  # default: pdf for access, json for portability


class ResponseIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    summary: str = Field(min_length=1, max_length=10_000)
    channel: ResponseChannel


class CloseIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    recipients_note: str | None = Field(default=None, max_length=2000)


class RejectIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=2000)
    duplicate_of: str | None = None
    excessive: bool = False


class LiftIn(BaseModel):
    """Lift a restriction; the person is told first (GDPR Art. 18(3)): by e-mail, or on
    TOLD_ON by other means."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=2000)
    told_on: datetime | None = None


class ExtendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=2000)
    told_on: datetime | None = None  # when the requester was told by other means


class ExportLink(BaseModel):
    """Where to download the export; each request for it is audited."""

    url: str
    file_name: str


class MyRequestIn(BaseModel):
    """A request a signed-in person makes about their own data."""

    model_config = ConfigDict(extra="forbid")
    request_type: RequestType
    details: str | None = Field(default=None, max_length=10_000)


class MyRequest(BaseModel):
    model_config = ConfigDict(frozen=True)
    name: str
    request_type: str
    status: str
    received_on: datetime
    due_on: date | None = None
    response_sent_on: datetime | None = None
    export_ready: bool
    can_withdraw: bool


class MyRequests(BaseModel):
    items: list[MyRequest]


class SubjectSearch(BaseModel):
    """Accounts, or parties that are people, whose id or name holds the text."""

    model_config = ConfigDict(extra="forbid")
    kind: Literal["user", "party"]
    text: str = Field(default="", max_length=140)


class SubjectOption(BaseModel):
    model_config = ConfigDict(frozen=True)
    value: str = pii()
    label: str = pii()


class SubjectOptions(BaseModel):
    items: list[SubjectOption]

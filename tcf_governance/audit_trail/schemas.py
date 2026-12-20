"""API types of the audit trail page (SEC-AUD-011)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii


class AuditEventOut(BaseModel):
    """One audit event as the auditor reads it."""

    model_config = ConfigDict(frozen=True)
    name: str
    timestamp: datetime
    event: str
    category: str
    user: str
    impersonated_by: str | None = None
    channel: str
    ref_doctype: str | None = None
    ref_name: str | None = None
    reason: str | None = pii(None)
    changes: dict[str, Any] | None = pii(None)  # {field: [before, after]}
    data: dict[str, Any] | None = pii(None)
    ip: str | None = pii(None)
    trace_id: str | None = None
    stream: str
    seq: int


class AuditEventPage(ListPage[AuditEventOut]):
    """One page of audit events."""


class AuditExport(BaseModel):
    """The events a query matches, as a CSV file."""

    filename: str
    content: str


class ChainCheck(BaseModel):
    """The last daily check of the audit chain; `checked` false before the first."""

    checked: bool
    verified_at: datetime | None = None
    intact: bool | None = None
    first_bad_seq: int | None = None

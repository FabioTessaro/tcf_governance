"""API types of the file controls page (BE-FILE-006): the policies as the code declares
them and as Core Settings tightens them, and the quarantine."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii


class PolicyValues(BaseModel):
    """The values a policy can be tightened on."""

    model_config = ConfigDict(frozen=True)
    max_size: int
    antivirus: str
    allowed_types: list[str] | None  # None: any type but programs
    storage_class: str
    retention_class: str


class PolicyRow(BaseModel):
    """One file policy of an installed app, or core's default."""

    model_config = ConfigDict(frozen=True)
    id: str
    app: str
    feature: str | None = None
    doctype: str | None = None
    field: str | None = None
    declared: PolicyValues
    effective: PolicyValues
    tightened: bool


class Policies(BaseModel):
    items: list[PolicyRow]


class TighteningIn(BaseModel):
    """A policy's tightening; every value empty removes it."""

    model_config = ConfigDict(extra="forbid")
    policy: str = Field(min_length=1)
    max_size: int | None = Field(default=None, gt=0)
    antivirus: Literal["async", "required"] | None = None
    allowed_types: list[str] | None = None  # empty: the code's types


class QuarantinedFile(BaseModel):
    """A file the antivirus has not released, as core's sdk lists it: metadata only. Its own
    model here, so the page's API types hold it (guide 31)."""

    model_config = ConfigDict(frozen=True)
    name: str
    file_name: str | None = pii(None)  # names may name people
    uploaded_by: str
    uploaded_on: datetime
    size: int | None = None
    content_type: str | None = None
    scan_status: str
    scan_detail: str | None = None
    source: str | None = None
    storage_class: str | None = None
    classification: str | None = None
    attached_to_doctype: str | None = None
    attached_to_name: str | None = None


class QuarantinePage(ListPage[QuarantinedFile]):
    """One page of the files the antivirus has not released."""

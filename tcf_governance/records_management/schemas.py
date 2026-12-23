"""API types of the records pages (BE-API-011, 012; guide 304): retention classes and legal
holds."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii

PeriodUnit = Literal["years", "months", "permanent"]
Trigger = Literal["creation", "closure", "release", "end of product life"]
Disposition = Literal["destroy", "anonymise", "archive", "review"]
Scope = Literal["Record", "Doctype", "Party"]


class RetentionClassOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    code: str
    label: str
    description: str | None = None
    retention_period: int
    period_unit: str
    trigger: str
    disposition: str
    classification: str | None = None
    used_by: list[str]  # the doctypes and file policies that name it
    can_delete: bool


class RetentionClassPage(ListPage[RetentionClassOut]):
    """One page of retention classes."""


class RetentionClassIn(BaseModel):
    """A new class (NEW) or the new values of one; its code never changes."""

    model_config = ConfigDict(extra="forbid")
    new: bool = False
    code: str = Field(min_length=1, max_length=60)
    label: str = Field(min_length=1, max_length=140)
    description: str | None = Field(default=None, max_length=1000)
    retention_period: int = Field(default=0, ge=0, le=200)
    period_unit: PeriodUnit
    trigger: Trigger
    disposition: Disposition
    classification: str | None = None


class CodeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=1)


class LegalHoldOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    name: str
    title: str
    status: str
    hold_owner: str
    scope_type: str
    reference_doctype: str | None = None
    reference_name: str | None = None
    party: str | None = None
    party_name: str | None = None
    from_date: date | None = None
    to_date: date | None = None
    reason: str = pii()
    released_on: datetime | None = None
    released_by: str | None = None


class LegalHoldPage(ListPage[LegalHoldOut]):
    """One page of legal holds."""


class LegalHoldIn(BaseModel):
    """A new hold (NAME empty) or the new values of an active one."""

    model_config = ConfigDict(extra="forbid")
    name: str | None = None
    title: str = Field(min_length=1, max_length=140)
    hold_owner: str | None = None  # default: whoever creates it
    scope_type: Scope
    reference_doctype: str | None = None
    reference_name: str | None = None
    party: str | None = None
    from_date: date | None = None
    to_date: date | None = None
    reason: str = Field(min_length=1, max_length=2000)


class HoldName(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)


class DoctypeOption(BaseModel):
    model_config = ConfigDict(frozen=True)
    value: str
    app: str


class DoctypeOptions(BaseModel):
    """The business doctypes a hold may name (those with a retention declaration)."""

    items: list[DoctypeOption]


class PartySearch(BaseModel):
    """Parties a hold may name, by name or code."""

    text: str = Field(default="", max_length=140)


class PartyOption(BaseModel):
    model_config = ConfigDict(frozen=True)
    value: str
    label: str


class PartyOptions(BaseModel):
    items: list[PartyOption]

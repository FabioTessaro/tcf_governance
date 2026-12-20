"""API types of the classification page: levels and authorisations (DOM-CLS-003, 005, 006)."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii


class LevelOut(BaseModel):
    """One level of the classification scheme."""

    model_config = ConfigDict(frozen=True)
    code: str
    label: str
    rank: int
    audit_reads: bool
    requires_authorisation: bool
    restricted_search: bool
    allowed_storage_classes: list[str]
    default_retention_class: str | None = None


class LevelPage(ListPage[LevelOut]):
    """One page of classification levels."""


class LevelIn(BaseModel):
    """A new level, or the new values of one; the code never changes."""

    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=140)
    rank: int = Field(ge=0, le=1000)
    audit_reads: bool = False
    requires_authorisation: bool = False
    restricted_search: bool = False
    allowed_storage_classes: list[str] = Field(default_factory=list)
    default_retention_class: str | None = None


class Option(BaseModel):
    """A choice: its value and what people call it."""

    value: str
    label: str


class LevelOptions(BaseModel):
    """What a level's form offers: the site's storage classes and retention classes."""

    storage_classes: list[str]
    retention_classes: list[Option]


class AuthorisationOut(BaseModel):
    """One user's authorisation for one level, over a period."""

    model_config = ConfigDict(frozen=True)
    name: str
    user: str = pii()
    full_name: str | None = pii(None)
    classification_level: str
    reason: str = pii()
    valid_from: date
    valid_to: date | None = None
    granted_by: str | None = pii(None)
    active: bool


class AuthorisationPage(ListPage[AuthorisationOut]):
    """One page of authorisations."""


class AuthorisationIn(BaseModel):
    """A new authorisation."""

    model_config = ConfigDict(extra="forbid")
    user: str = pii()
    classification_level: str
    reason: str = pii(min_length=1, max_length=1000)
    valid_from: date | None = None
    valid_to: date | None = None


class AuthorisationRef(BaseModel):
    """An authorisation, by its name."""

    model_config = ConfigDict(extra="forbid")
    name: str


class UserSearch(BaseModel):
    """Accounts whose id or name holds the text."""

    model_config = ConfigDict(extra="forbid")
    text: str = Field(default="", max_length=140)


class UserOption(BaseModel):
    """An account to choose."""

    user: str = pii()
    full_name: str | None = pii(None)


class UserOptions(BaseModel):
    """At most 20 matching accounts."""

    items: list[UserOption]

"""API types of the party reference lists page: Party Types and Identifier Types
(DOM-PTY-011)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage


class PartyTypeOut(BaseModel):
    """A role a party plays (customer, supplier, ...)."""

    model_config = ConfigDict(frozen=True)
    code: str
    label: str
    profile_doctype: str | None = None
    is_active: bool


class PartyTypePage(ListPage[PartyTypeOut]):
    """One page of party types."""


class PartyTypeIn(BaseModel):
    """A new party type, or the new values of one; the code never changes."""

    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=140)
    profile_doctype: str | None = None
    is_active: bool = True


class IdentifierTypeOut(BaseModel):
    """A kind of identifier a party may hold (VAT number, DUNS, ...)."""

    model_config = ConfigDict(frozen=True)
    code: str
    label: str
    validation_pattern: str | None = None


class IdentifierTypePage(ListPage[IdentifierTypeOut]):
    """One page of identifier types."""


class IdentifierTypeIn(BaseModel):
    """A new identifier type, or the new values of one; the code never changes."""

    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=140)
    validation_pattern: str | None = Field(default=None, max_length=500)

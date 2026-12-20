"""API types of the party directory: parties, their types, identifiers and members
(DOM-PTY-001…011)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii

from tcf_governance.access_management.schemas import EMAIL

Kind = Literal["Organisation", "Person"]
Status = Literal["Active", "Inactive"]


class PartyRow(BaseModel):
    """One party in the directory."""

    model_config = ConfigDict(frozen=True)
    name: str
    party_name: str = pii()  # a person's name
    kind: str
    status: str
    classification: str
    types: list[str]  # the party types it holds today


class PartyListPage(ListPage[PartyRow]):
    """One page of parties."""


class PartyRef(BaseModel):
    """A party, by its id."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)


class PartyRoleIO(BaseModel):
    """A party type the party holds, over a period."""

    model_config = ConfigDict(extra="forbid")
    party_type: str = Field(min_length=1)
    valid_from: date | None = None
    valid_to: date | None = None


class IdentifierIO(BaseModel):
    """An identifier of the party (VAT number, registration number…)."""

    model_config = ConfigDict(extra="forbid")
    identifier_type: str = Field(min_length=1)
    value: str = pii(min_length=1, max_length=140)
    valid_from: date | None = None
    valid_to: date | None = None


class MemberOut(BaseModel):
    """An external user who acts for the party."""

    model_config = ConfigDict(frozen=True)
    name: str
    user: str = pii()
    full_name: str | None = pii(None)
    member_role: str | None = pii(None)
    is_primary: bool
    valid_from: date | None = None
    valid_to: date | None = None
    active: bool


class PartyOut(BaseModel):
    """A party with its types, identifiers and members."""

    model_config = ConfigDict(frozen=True)
    name: str
    party_name: str = pii()
    kind: str
    status: str
    parent_party: str | None = None
    classification: str
    roles: list[PartyRoleIO]
    identifiers: list[IdentifierIO]
    screening_status: str | None = None
    screening_checked_on: datetime | None = None
    members: list[MemberOut]


class PartyIn(BaseModel):
    """A new party (no name), or the new values of one."""

    model_config = ConfigDict(extra="forbid")
    name: str | None = None
    party_name: str = pii(min_length=1, max_length=140)
    kind: Kind
    status: Status = "Active"
    parent_party: str | None = None
    classification: str = Field(min_length=1)
    roles: list[PartyRoleIO] = Field(default_factory=list)
    identifiers: list[IdentifierIO] = Field(default_factory=list)


class MemberIn(BaseModel):
    """A new member: an existing external account (user), or a new one invited by email."""

    model_config = ConfigDict(extra="forbid")
    party: str = Field(min_length=1)
    user: str | None = None
    email: str | None = pii(None, pattern=EMAIL, max_length=140)
    first_name: str | None = pii(None, max_length=140)
    last_name: str | None = pii(None, max_length=140)
    member_role: str | None = pii(None, max_length=140)
    is_primary: bool = False
    valid_from: date | None = None


class MemberRef(BaseModel):
    """A membership, by its id."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)


class Option(BaseModel):
    """A choice: its value and what people call it."""

    value: str
    label: str


class PartyOptions(BaseModel):
    """What the party form offers."""

    party_types: list[Option]
    identifier_types: list[Option]
    classifications: list[Option]


class UserSearch(BaseModel):
    """External accounts whose id or name holds the text."""

    model_config = ConfigDict(extra="forbid")
    text: str = ""


class ExternalUser(BaseModel):
    """An external account to choose."""

    user: str = pii()
    full_name: str | None = pii(None)


class ExternalUsers(BaseModel):
    """At most 20 matching external accounts."""

    items: list[ExternalUser]

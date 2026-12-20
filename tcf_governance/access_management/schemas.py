"""API types of the accounts page (SEC-BASE-010): the access review, an account's access,
and the roles the Access Manager may grant."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class AccountOut(BaseModel):
    """One account of the access review, and whether the reader may change it."""

    model_config = ConfigDict(frozen=True)
    user: str
    full_name: str | None = pii(None)
    user_type: str
    enabled: bool
    roles: list[str]
    parties: list[str]
    service_account: bool
    last_login: datetime | None = None
    last_active: datetime | None = None
    manageable: bool


class AccountPage(ListPage[AccountOut]):
    """One page of the access review."""


class AccountRef(BaseModel):
    """An account, by its id."""

    model_config = ConfigDict(extra="forbid")
    user: str = Field(min_length=1)


class AccountIn(BaseModel):
    """A new internal account; it sets its password from the emailed link."""

    model_config = ConfigDict(extra="forbid")
    email: str = Field(pattern=EMAIL, max_length=140)
    first_name: str = Field(min_length=1, max_length=140)
    last_name: str | None = Field(default=None, max_length=140)
    roles: list[str] = Field(default_factory=list)
    send_link: bool = True


class EnabledIn(BaseModel):
    """Turn an account on or off."""

    model_config = ConfigDict(extra="forbid")
    user: str = Field(min_length=1)
    enabled: bool


class RolesIn(BaseModel):
    """The assignable roles an account should hold; its other roles stay."""

    model_config = ConfigDict(extra="forbid")
    user: str = Field(min_length=1)
    roles: list[str]


class AssignableRoles(BaseModel):
    """The roles the Access Manager may grant and revoke."""

    roles: list[str]


class AssignableIn(BaseModel):
    """A new list of assignable roles."""

    model_config = ConfigDict(extra="forbid")
    roles: list[str]


class ReviewExport(BaseModel):
    """The access review as CSV, filtered as the table is."""

    filename: str
    content: str

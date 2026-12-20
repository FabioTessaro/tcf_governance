"""API types of the integration clients page (BE-API-011, 012): clients, their scopes and
their keys."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage


class ClientOut(BaseModel):
    """An external system that calls the integration API, for one party."""

    model_config = ConfigDict(frozen=True)
    client_name: str
    enabled: bool
    party: str
    party_name: str | None = None
    service_user: str
    rate_limit: int
    scopes: list[str]
    description: str | None = None
    has_key: bool  # whether it holds an API key now; never the key itself


class ClientPage(ListPage[ClientOut]):
    """One page of integration clients."""


class ClientIn(BaseModel):
    """A new client, or the new values of one; the name and the party never change."""

    model_config = ConfigDict(extra="forbid")
    client_name: str = Field(min_length=1, max_length=140)
    enabled: bool = True
    party: str = Field(min_length=1)
    rate_limit: int = Field(default=300, ge=1, le=100_000)
    scopes: list[str] = Field(default_factory=list)
    description: str | None = Field(default=None, max_length=1000)


class KeyIn(BaseModel):
    """A key rotation or revocation, with its reason for the audit trail."""

    model_config = ConfigDict(extra="forbid")
    client: str = Field(min_length=1)
    reason: str | None = Field(default=None, max_length=500)


class Credentials(BaseModel):
    """A client's new key and secret: shown once, to whoever rotated them, never stored in
    clear (SEC-OBS-005)."""

    client: str
    api_key: str
    api_secret: str


class PartySearch(BaseModel):
    """Parties whose name holds the text."""

    model_config = ConfigDict(extra="forbid")
    text: str = ""


class PartyOption(BaseModel):
    value: str
    label: str


class PartyOptions(BaseModel):
    """At most 20 matching active parties."""

    items: list[PartyOption]

"""API types of the platform settings page (DOM-SET-001…004, DOM-CAP-004)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from tcf_governance.platform_settings.constants import SESSION_MINUTES_MAX, SESSION_MINUTES_MIN


class CapabilityChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    capability: str
    app: str


class SettingsIn(BaseModel):
    """Core Settings' values the Platform Administrator keeps."""

    model_config = ConfigDict(extra="forbid")
    portal_name: str = Field(default="", max_length=140)
    capability_providers: list[CapabilityChoice] = Field(default_factory=list)
    rate_limit_default: int = Field(ge=1, le=100_000)
    rate_limit_write: int = Field(ge=1, le=100_000)
    rate_limit_expensive: int = Field(ge=1, le=100_000)
    rate_limit_guest: int = Field(ge=1, le=100_000)
    session_minutes_system_users: int = Field(ge=SESSION_MINUTES_MIN, le=SESSION_MINUTES_MAX)
    session_minutes_website_users: int = Field(ge=SESSION_MINUTES_MIN, le=SESSION_MINUTES_MAX)


class CapabilityOption(BaseModel):
    """A capability and the installed apps that provide it; the fallback serves when none is
    chosen (DOM-CAP-004)."""

    capability: str
    providers: list[str]


class SettingsOut(SettingsIn):
    capabilities: list[CapabilityOption]
    can_edit: bool

"""Typed settings accessor of tcf_governance (DOM-SET-002).

The only way code reads Governance Settings (DOM-SET-001): cached, cleared when the Single is
saved (its controller's on_update).
"""

from pydantic import BaseModel, ConfigDict
from tcf_core.sdk.settings import SettingsAccessor


class AssignableRole(BaseModel):
    """A role the Access Manager may grant and revoke (SEC-BASE-010)."""

    model_config = ConfigDict(frozen=True)
    role: str


class Settings(BaseModel):
    """Settings of tcf_governance, with their defaults."""

    model_config = ConfigDict(frozen=True)
    # None by default: a System Manager chooses them.
    assignable_roles: tuple[AssignableRole, ...] = ()


settings = SettingsAccessor("Governance Settings", Settings)

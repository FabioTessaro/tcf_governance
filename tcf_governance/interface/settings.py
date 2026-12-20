"""Typed settings accessor of tcf_governance (DOM-SET-002).

The only way code reads the settings of tcf_governance. There is no `Governance
Settings` doctype yet (DOM-SET-001): add one only if business admins need
runtime settings, then read it here, cached and invalidated on save.
"""

from pydantic import BaseModel, ConfigDict


class Settings(BaseModel):
    """Settings of tcf_governance, with their defaults."""

    model_config = ConfigDict(frozen=True)


def settings() -> Settings:
    """Return the current settings of tcf_governance."""
    return Settings()

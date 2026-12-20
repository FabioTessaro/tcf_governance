"""Portal API of the platform settings page (DOM-SET-001…004, DOM-CAP-004): the Platform
Administrator keeps the portal's name, the capability providers, rate limits and session
lifetimes; the Auditor and the Security Manager read them."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.roles import AUDITOR, PLATFORM_ADMINISTRATOR, SECURITY_MANAGER

from tcf_governance.platform_settings import queries, service
from tcf_governance.platform_settings.schemas import SettingsIn, SettingsOut
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (PLATFORM_ADMINISTRATOR, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR, SECURITY_MANAGER)


@portal_api(roles=READERS)
def settings() -> SettingsOut:
    return queries.read()


@portal_api(roles=EDITORS, write=True)
def save(data: SettingsIn) -> SettingsOut:
    return service.save(data)

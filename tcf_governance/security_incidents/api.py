"""Portal API of the security incidents page (BE-API-011…013; guide 309): the Security
Manager and the Data Protection Officer record and handle incidents; the Auditor reads them."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, DATA_PROTECTION_OFFICER, SECURITY_MANAGER

from tcf_governance.security_incidents import queries, service
from tcf_governance.security_incidents.schemas import (
    IncidentIn,
    IncidentName,
    IncidentOut,
    IncidentPage,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (SECURITY_MANAGER, DATA_PROTECTION_OFFICER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def incidents(data: ListQuery) -> IncidentPage:
    return queries.incidents(data)


@portal_api(roles=READERS)
def incident(data: IncidentName) -> IncidentOut:
    return queries.incident(data.name)


@portal_api(roles=EDITORS, write=True)
def save_incident(data: IncidentIn) -> IncidentOut:
    return queries.incident(service.save(data).name)

"""Portal API of the integration clients page (BE-API-011…013): the Integration Manager
keeps clients, their scopes and keys; the Auditor reads them, never a secret."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, INTEGRATION_MANAGER

from tcf_governance.integration_clients import queries, service
from tcf_governance.integration_clients.schemas import (
    ClientIn,
    ClientOut,
    ClientPage,
    Credentials,
    KeyIn,
    PartyOptions,
    PartySearch,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (INTEGRATION_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def clients(data: ListQuery) -> ClientPage:
    return queries.clients(data)


@portal_api(roles=EDITORS)
def parties(data: PartySearch) -> PartyOptions:
    return queries.party_options(data.text)


@portal_api(roles=EDITORS, write=True)
def create_client(data: ClientIn) -> ClientOut:
    return service.create_client(data)


@portal_api(roles=EDITORS, write=True)
def update_client(data: ClientIn) -> ClientOut:
    return service.update_client(data)


@portal_api(roles=EDITORS, write=True, rate="expensive")
def rotate_key(data: KeyIn) -> Credentials:
    return service.rotate_key(data)


@portal_api(roles=EDITORS, write=True)
def revoke_key(data: KeyIn) -> ClientOut:
    return service.revoke_key(data)

"""Portal API of the party reference lists page (DOM-PTY-011): Party Managers edit Party
Types and Identifier Types, Auditors read them."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER

from tcf_governance.reference_lists import queries, service
from tcf_governance.reference_lists.schemas import (
    IdentifierTypeIn,
    IdentifierTypeOut,
    IdentifierTypePage,
    PartyTypeIn,
    PartyTypeOut,
    PartyTypePage,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (PARTY_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def party_types(data: ListQuery) -> PartyTypePage:
    return queries.party_types(data)


@portal_api(roles=EDITORS, write=True)
def create_party_type(data: PartyTypeIn) -> PartyTypeOut:
    return service.save_party_type(data, new=True)


@portal_api(roles=EDITORS, write=True)
def update_party_type(data: PartyTypeIn) -> PartyTypeOut:
    return service.save_party_type(data, new=False)


@portal_api(roles=READERS)
def identifier_types(data: ListQuery) -> IdentifierTypePage:
    return queries.identifier_types(data)


@portal_api(roles=EDITORS, write=True)
def create_identifier_type(data: IdentifierTypeIn) -> IdentifierTypeOut:
    return service.save_identifier_type(data, new=True)


@portal_api(roles=EDITORS, write=True)
def update_identifier_type(data: IdentifierTypeIn) -> IdentifierTypeOut:
    return service.save_identifier_type(data, new=False)

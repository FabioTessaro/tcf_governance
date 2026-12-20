"""Portal API of the temporary party directory (DOM-PTY-001…011, SYS-APP-010): the Party
Manager keeps parties and their members; the Auditor reads."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, PARTY_MANAGER

from tcf_governance.party_directory import queries, service
from tcf_governance.party_directory.schemas import (
    ExternalUsers,
    MemberIn,
    MemberRef,
    PartyIn,
    PartyListPage,
    PartyOptions,
    PartyOut,
    PartyRef,
    UserSearch,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (PARTY_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def parties(data: ListQuery) -> PartyListPage:
    return queries.parties(data)


@portal_api(roles=READERS)
def party(data: PartyRef) -> PartyOut:
    return queries.party(data.name)


@portal_api(roles=READERS)
def options() -> PartyOptions:
    return queries.options()


@portal_api(roles=EDITORS)
def external_users(data: UserSearch) -> ExternalUsers:
    return queries.external_users(data.text)


@portal_api(roles=EDITORS, write=True)
def save_party(data: PartyIn) -> PartyOut:
    return service.save_party(data)


@portal_api(roles=EDITORS, write=True)
def add_member(data: MemberIn) -> PartyOut:
    return service.add_member(data)


@portal_api(roles=EDITORS, write=True)
def end_member(data: MemberRef) -> PartyOut:
    return service.end_member(data.name)

"""Portal API of the classification page (DOM-CLS-003, 005, 006): Security Managers edit
the levels and grant or revoke authorisations, Auditors read them."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, SECURITY_MANAGER

from tcf_governance.classification_levels import queries, service
from tcf_governance.classification_levels.schemas import (
    AuthorisationIn,
    AuthorisationPage,
    AuthorisationRef,
    LevelIn,
    LevelOptions,
    LevelOut,
    LevelPage,
    UserOptions,
    UserSearch,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (SECURITY_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def levels(data: ListQuery) -> LevelPage:
    return queries.levels(data)


@portal_api(roles=EDITORS)
def level_options() -> LevelOptions:
    return queries.level_options()


@portal_api(roles=EDITORS, write=True)
def create_level(data: LevelIn) -> LevelOut:
    return service.save_level(data, new=True)


@portal_api(roles=EDITORS, write=True)
def update_level(data: LevelIn) -> LevelOut:
    return service.save_level(data, new=False)


@portal_api(roles=READERS)
def authorisations(data: ListQuery) -> AuthorisationPage:
    return queries.authorisations(data)


@portal_api(roles=EDITORS)
def users(data: UserSearch) -> UserOptions:
    return queries.user_options(data.text)


@portal_api(roles=EDITORS, write=True)
def grant(data: AuthorisationIn) -> AuthorisationRef:
    return AuthorisationRef(name=service.grant(data))


@portal_api(roles=EDITORS, write=True)
def revoke(data: AuthorisationRef) -> None:
    service.revoke(data.name)

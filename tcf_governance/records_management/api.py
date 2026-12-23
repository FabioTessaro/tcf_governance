"""Portal API of the records pages (BE-API-011…013; guide 304): the Records Manager keeps the
retention classes and legal holds; the Auditor reads them. Disposition is not built yet
(SEC-REC-003)."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, RECORDS_MANAGER

from tcf_governance.records_management import queries, service
from tcf_governance.records_management.schemas import (
    CodeIn,
    DoctypeOptions,
    HoldName,
    LegalHoldIn,
    LegalHoldOut,
    LegalHoldPage,
    PartyOptions,
    PartySearch,
    RetentionClassIn,
    RetentionClassOut,
    RetentionClassPage,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (RECORDS_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def retention_classes(data: ListQuery) -> RetentionClassPage:
    return queries.classes(data)


@portal_api(roles=EDITORS, write=True)
def save_retention_class(data: RetentionClassIn) -> RetentionClassOut:
    return queries.retention_class(service.save_class(data).name)


@portal_api(roles=EDITORS, write=True)
def delete_retention_class(data: CodeIn) -> RetentionClassPage:
    service.delete_class(data.code)
    return queries.classes(ListQuery())


@portal_api(roles=READERS)
def legal_holds(data: ListQuery) -> LegalHoldPage:
    return queries.holds(data)


@portal_api(roles=EDITORS)
def hold_doctypes() -> DoctypeOptions:
    return queries.doctype_options()


@portal_api(roles=EDITORS)
def hold_parties(data: PartySearch) -> PartyOptions:
    return queries.party_options(data.text)


@portal_api(roles=EDITORS, write=True)
def save_legal_hold(data: LegalHoldIn) -> LegalHoldOut:
    return queries.hold(service.save_hold(data).name)


@portal_api(roles=EDITORS, write=True)
def release_legal_hold(data: HoldName) -> LegalHoldOut:
    return queries.hold(service.release_hold(data.name).name)

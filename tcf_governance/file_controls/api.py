"""Portal API of the file controls page (BE-FILE-006, guide 208 §4): the Security Manager
tightens file policies and watches the quarantine; the Auditor reads both."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, SECURITY_MANAGER

from tcf_governance.file_controls import queries, service
from tcf_governance.file_controls.schemas import Policies, PolicyRow, QuarantinePage, TighteningIn
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (SECURITY_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def policies() -> Policies:
    return queries.policies()


@portal_api(roles=EDITORS, write=True)
def tighten(data: TighteningIn) -> PolicyRow:
    return service.tighten(data)


@portal_api(roles=READERS)
def quarantine(data: ListQuery) -> QuarantinePage:
    return queries.quarantine(data)

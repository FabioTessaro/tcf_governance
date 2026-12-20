"""Portal API of the accounts page (SEC-BASE-010): the Access Manager reviews accounts,
creates internal ones, turns them on and off and grants the assignable roles; a System
Manager edits that list; the Auditor reads."""

from __future__ import annotations

from frappe.utils import now_datetime
from tcf_core.sdk import audit
from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import ACCESS_MANAGER, AUDITOR

from tcf_governance.access_management import queries, service
from tcf_governance.access_management.schemas import (
    AccountIn,
    AccountOut,
    AccountPage,
    AccountRef,
    AssignableIn,
    AssignableRoles,
    EnabledIn,
    ReviewExport,
    RolesIn,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

EDITORS = (ACCESS_MANAGER, SYSTEM_MANAGER)
READERS = (*EDITORS, AUDITOR)


@portal_api(roles=READERS)
def accounts(data: ListQuery) -> AccountPage:
    return queries.accounts(data)


@portal_api(roles=READERS, write=True, rate="expensive")
def export_review(data: ListQuery) -> ReviewExport:
    content = queries.review_csv(data)
    audit.audit("access_review_exported", category="security", filters=data.model_dump()["filters"])
    stamp = now_datetime().strftime("%Y%m%d-%H%M")
    return ReviewExport(filename=f"access-review-{stamp}.csv", content=content)


@portal_api(roles=READERS)
def assignable() -> AssignableRoles:
    return AssignableRoles(roles=queries.assignable())


@portal_api(roles=EDITORS, write=True)
def create_account(data: AccountIn) -> AccountOut:
    return service.create_account(data)


@portal_api(roles=EDITORS, write=True)
def set_enabled(data: EnabledIn) -> AccountOut:
    return service.set_enabled(data)


@portal_api(roles=EDITORS, write=True)
def set_roles(data: RolesIn) -> AccountOut:
    return service.set_roles(data)


@portal_api(roles=EDITORS, write=True)
def send_link(data: AccountRef) -> None:
    service.send_link(data.user)


@portal_api(roles=(SYSTEM_MANAGER,))
def role_options() -> AssignableRoles:
    return AssignableRoles(roles=queries.role_options())


@portal_api(roles=(SYSTEM_MANAGER,), write=True)
def save_assignable(data: AssignableIn) -> AssignableRoles:
    return service.save_assignable(data)

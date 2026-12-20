"""Portal API of the audit trail page: Auditors and System Managers read and export the
trail (SEC-AUD-011). Reads go through `sdk.audit`, which applies the doctype permissions."""

from __future__ import annotations

from frappe.utils import now_datetime
from tcf_core.sdk import audit
from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR

from tcf_governance.audit_trail.schemas import (
    AuditEventOut,
    AuditEventPage,
    AuditExport,
    ChainCheck,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

READERS = (AUDITOR, SYSTEM_MANAGER)


@portal_api(roles=READERS)
def events(data: ListQuery) -> AuditEventPage:
    """One page of the audit events, filtered and sorted as DATA asks."""
    page = audit.events(data)
    return AuditEventPage(
        items=[AuditEventOut(**row.model_dump()) for row in page.items],
        total=page.total,
        page=page.page,
    )


@portal_api(roles=READERS, write=True, rate="expensive")
def export(data: ListQuery) -> AuditExport:
    """Every event DATA's filters match, as CSV; the export is itself audited."""
    stamp = now_datetime().strftime("%Y%m%d-%H%M%S")
    return AuditExport(filename=f"audit-trail-{stamp}.csv", content=audit.export_csv(data))


@portal_api(roles=READERS)
def verification() -> ChainCheck:
    """The last daily check of the main audit chain (SEC-AUD-006)."""
    last = audit.last_verification()
    if last is None:
        return ChainCheck(checked=False)
    return ChainCheck(
        checked=True,
        verified_at=last.verified_at,
        intact=last.intact,
        first_bad_seq=last.first_bad_seq,
    )

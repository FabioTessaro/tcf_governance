"""Reads of the file controls page, through core's sdk; the API checks the role."""

from __future__ import annotations

from tcf_core.sdk import files
from tcf_core.sdk.pagination import ListQuery

from tcf_governance.file_controls.schemas import (
    Policies,
    PolicyRow,
    PolicyValues,
    QuarantinedFile,
    QuarantinePage,
)


def _values(policy: files.FilePolicy) -> PolicyValues:
    return PolicyValues(
        max_size=policy.max_size,
        antivirus=str(policy.antivirus),
        allowed_types=sorted(policy.allowed_types) if policy.allowed_types is not None else None,
        storage_class=policy.storage_class,
        retention_class=policy.retention_class,
    )


def policies() -> Policies:
    return Policies(
        items=[
            PolicyRow(
                id=p.id,
                app=p.app,
                feature=p.feature,
                doctype=p.doctype,
                field=p.field,
                declared=_values(p.declared),
                effective=_values(p.effective),
                tightened=p.declared != p.effective,
            )
            for p in files.policies()
        ]
    )


def policy(policy_id: str) -> PolicyRow:
    return next(row for row in policies().items if row.id == policy_id)


def quarantine(query: ListQuery) -> QuarantinePage:
    page = files.quarantine(query)
    items = [QuarantinedFile.model_validate(row.model_dump()) for row in page.items]
    return QuarantinePage(items=items, total=page.total, page=page.page)

"""Reads of the records pages, with the reader's permissions on Retention Class and Legal Hold
(Records Manager, Auditor)."""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk import files, records
from tcf_core.sdk.errors import CoreErrors
from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.records_management.constants import (
    DEFAULT_CLASS,
    LEGAL_HOLD,
    RETENTION_CLASS,
)
from tcf_governance.records_management.schemas import (
    DoctypeOption,
    DoctypeOptions,
    LegalHoldOut,
    LegalHoldPage,
    PartyOption,
    PartyOptions,
    RetentionClassOut,
    RetentionClassPage,
)

CLASSES = ListSpec(
    doctype=RETENTION_CLASS,
    fields={
        "code": "code",
        "label": "label",
        "description": "description",
        "retention_period": "retention_period",
        "period_unit": "period_unit",
        "trigger": "`trigger`",
        "disposition": "disposition",
        "classification": "classification",
    },
    sortable={"code", "label", "retention_period"},
    filterable={"code": TEXT_OPERATORS, "label": TEXT_OPERATORS, "disposition": {"equals"}},
    default_sort=[ListSort(field="code")],
)

HOLDS = ListSpec(
    doctype=LEGAL_HOLD,
    fields={
        "name": "name",
        "title": "title",
        "status": "status",
        "hold_owner": "hold_owner",
        "scope_type": "scope_type",
        "reference_doctype": "reference_doctype",
        "reference_name": "reference_name",
        "party": "party",
        "from_date": "from_date",
        "to_date": "to_date",
        "reason": "reason",
        "released_on": "released_on",
        "released_by": "released_by",
    },
    sortable={"name", "title", "status"},
    filterable={"title": TEXT_OPERATORS, "status": {"equals"}, "scope_type": {"equals"}},
    default_sort=[ListSort(field="name", order="desc")],
)


def usage() -> dict[str, list[str]]:
    """Retention class code → what names it: doctypes and file policies."""
    used: dict[str, list[str]] = {}
    for d in records.declarations():
        used.setdefault(d.retention_class, []).append(d.doctype)
    for p in files.policies():
        label = f"{p.doctype or 'default'}{'.' + p.field if p.field else ''} (files)"
        used.setdefault(p.effective.retention_class, []).append(label)
    return {code: sorted(set(names)) for code, names in used.items()}


def classes(query: ListQuery) -> RetentionClassPage:
    page = CLASSES.read(query)
    used = usage()
    can_delete = bool(frappe.has_permission(RETENTION_CLASS, "delete"))
    return RetentionClassPage(
        items=[_class(row, used, can_delete) for row in page.items],
        total=page.total,
        page=page.page,
    )


def retention_class(code: str) -> RetentionClassOut:
    if not frappe.db.exists(RETENTION_CLASS, code):
        raise CoreErrors.NOT_FOUND()
    row = frappe.db.get_value(RETENTION_CLASS, code, list(CLASSES.fields.values()), as_dict=True)
    return _class(dict(row), usage(), bool(frappe.has_permission(RETENTION_CLASS, "delete")))


def _class(row: dict[str, Any], used: dict[str, list[str]], can_delete: bool) -> RetentionClassOut:
    names = used.get(row["code"], [])
    values: dict[str, Any] = {k: row.get(k.strip("`")) for k in CLASSES.fields}
    return RetentionClassOut(
        **values,
        used_by=names,
        can_delete=can_delete and not names and row["code"] != DEFAULT_CLASS,
    )


def holds(query: ListQuery) -> LegalHoldPage:
    page = HOLDS.read(query)
    parties = {row["party"] for row in page.items if row["party"]}
    names = (
        dict(
            frappe.get_list(
                "Party",
                filters={"name": ["in", list(parties)]},
                fields=["name", "party_name"],
                as_list=True,
            )
        )
        if parties
        else {}
    )
    return LegalHoldPage(
        items=[LegalHoldOut(**row, party_name=names.get(row["party"])) for row in page.items],
        total=page.total,
        page=page.page,
    )


def hold(name: str) -> LegalHoldOut:
    if not frappe.db.exists(LEGAL_HOLD, name) or not frappe.has_permission(
        LEGAL_HOLD, "read", name
    ):
        raise CoreErrors.NOT_FOUND()
    row = frappe.db.get_value(LEGAL_HOLD, name, list(HOLDS.fields.values()), as_dict=True)
    party_name = frappe.db.get_value("Party", row.party, "party_name") if row.party else None
    return LegalHoldOut(**row, party_name=party_name)


def doctype_options() -> DoctypeOptions:
    return DoctypeOptions(
        items=[DoctypeOption(value=d.doctype, app=d.app) for d in records.declarations()]
    )


PARTY_OPTIONS = 20


def party_options(text: str) -> PartyOptions:
    """At most PARTY_OPTIONS parties matching TEXT, of any kind."""
    like = f"%{text.strip()}%"
    # perm-bypass: a hold may name any party, whether or not the Records Manager reads parties.
    rows = frappe.get_all(
        "Party",
        or_filters={"name": ["like", like], "party_name": ["like", like]},
        fields=["name", "party_name"],
        order_by="party_name asc",
        limit=PARTY_OPTIONS,
    )
    return PartyOptions(
        items=[PartyOption(value=r.name, label=r.party_name or r.name) for r in rows]
    )

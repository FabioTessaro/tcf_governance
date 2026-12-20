"""Reads of the party directory, with the reader's permissions on core's party doctypes
(Party Manager, Auditor), and the choices the forms offer."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.utils import getdate, today
from tcf_core.sdk.errors import CoreErrors
from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.party_directory.constants import (
    CLASSIFICATION_LEVEL,
    IDENTIFIER_TYPE,
    PARTY,
    PARTY_MEMBER,
    PARTY_ROLE,
    PARTY_TYPE,
    USER_OPTIONS,
)
from tcf_governance.party_directory.schemas import (
    ExternalUser,
    ExternalUsers,
    IdentifierIO,
    MemberOut,
    Option,
    PartyListPage,
    PartyOptions,
    PartyOut,
    PartyRoleIO,
    PartyRow,
)

PARTIES = ListSpec(
    doctype=PARTY,
    fields={
        "name": "name",
        "party_name": "party_name",
        "kind": "kind",
        "status": "status",
        "classification": "classification",
    },
    sortable={"name", "party_name", "kind", "status"},
    filterable={
        "name": TEXT_OPERATORS,
        "party_name": TEXT_OPERATORS,
        "kind": {"equals"},
        "status": {"equals"},
        "classification": {"equals"},
    },
    default_sort=[ListSort(field="party_name")],
)


def _valid(row: Any) -> bool:
    on = getdate(today())
    starts = getdate(row.get("valid_from")) if row.get("valid_from") else None
    ends = getdate(row.get("valid_to")) if row.get("valid_to") else None
    return (starts is None or starts <= on) and (ends is None or ends >= on)


def parties(query: ListQuery) -> PartyListPage:
    page = PARTIES.read(query)
    names = [row["name"] for row in page.items]
    types: dict[str, list[str]] = {}
    if names:
        # perm-bypass: the roles of the parties the reader's permissions already listed.
        for row in frappe.get_all(
            PARTY_ROLE,
            filters={"parent": ["in", names], "parenttype": PARTY},
            fields=["parent", "party_type", "valid_from", "valid_to"],
            order_by="idx asc",
        ):
            if _valid(row):
                types.setdefault(row.parent, []).append(row.party_type)
    return PartyListPage(
        items=[PartyRow(**row, types=types.get(row["name"], [])) for row in page.items],
        total=page.total,
        page=page.page,
    )


def party(name: str) -> PartyOut:
    if not frappe.db.exists(PARTY, name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(PARTY, name)
    doc.check_permission("read")
    return PartyOut(
        name=doc.name,
        party_name=doc.party_name,
        kind=doc.kind,
        status=doc.status,
        parent_party=doc.parent_party or None,
        classification=doc.classification,
        roles=[
            PartyRoleIO(party_type=r.party_type, valid_from=r.valid_from, valid_to=r.valid_to)
            for r in doc.get("roles")
        ],
        identifiers=[
            IdentifierIO(
                identifier_type=r.identifier_type,
                value=r.value,
                valid_from=r.valid_from,
                valid_to=r.valid_to,
            )
            for r in doc.get("identifiers")
        ],
        screening_status=doc.screening_status or None,
        screening_checked_on=doc.screening_checked_on or None,
        members=members(name),
    )


def members(party_name: str) -> list[MemberOut]:
    rows = frappe.get_list(
        PARTY_MEMBER,
        filters={"party": party_name},
        fields=["name", "user", "member_role", "is_primary", "valid_from", "valid_to"],
        order_by="is_primary desc, user asc",
    )
    names = _full_names({row.user for row in rows})
    return [
        MemberOut(
            name=row.name,
            user=row.user,
            full_name=names.get(row.user),
            member_role=row.member_role or None,
            is_primary=bool(row.is_primary),
            valid_from=row.valid_from,
            valid_to=row.valid_to,
            active=_valid(row),
        )
        for row in rows
    ]


def _full_names(users: set[str]) -> dict[str, str]:
    if not users:
        return {}
    # perm-bypass: the names of the members the reader's permissions already listed.
    rows = frappe.get_all(
        "User", filters={"name": ["in", list(users)]}, fields=["name", "full_name"]
    )
    return {row.name: row.full_name for row in rows if row.full_name}


def options() -> PartyOptions:
    def choices(doctype: str, value: str, label: str, filters: dict[str, Any]) -> list[Option]:
        # perm-bypass: the form offers every active code by its label; reference lists hold
        # no personal data.
        rows = frappe.get_all(
            doctype, filters=filters, fields=[value, label], order_by=f"{label} asc"
        )
        return [Option(value=row[value], label=row[label] or row[value]) for row in rows]

    return PartyOptions(
        party_types=choices(PARTY_TYPE, "code", "label", {"is_active": 1}),
        identifier_types=choices(IDENTIFIER_TYPE, "code", "label", {}),
        classifications=choices(CLASSIFICATION_LEVEL, "code", "label", {}),
    )


def external_users(text: str) -> ExternalUsers:
    filters: list[Any] = [["enabled", "=", 1], ["user_type", "=", "Website User"]]
    or_filters = (
        [["name", "like", f"%{text}%"], ["full_name", "like", f"%{text}%"]] if text else None
    )
    # perm-bypass: the member form chooses an external account; ids and names of at most
    # USER_OPTIONS enabled Website Users, for the Party Manager (checked by the API).
    rows = frappe.get_all(
        "User",
        filters=filters,
        or_filters=or_filters,
        fields=["name", "full_name"],
        order_by="full_name asc",
        limit=USER_OPTIONS,
    )
    return ExternalUsers(
        items=[ExternalUser(user=row.name, full_name=row.full_name) for row in rows]
    )

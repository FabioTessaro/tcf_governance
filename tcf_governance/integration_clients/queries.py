"""Reads of the integration clients page, with the reader's permissions on Integration
Client (Integration Manager, Auditor)."""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk.errors import CoreErrors
from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.integration_clients.constants import CLIENT
from tcf_governance.integration_clients.schemas import (
    ClientOut,
    ClientPage,
    PartyOption,
    PartyOptions,
)

PARTY_OPTIONS = 20

CLIENTS = ListSpec(
    doctype=CLIENT,
    fields={
        "client_name": "client_name",
        "enabled": "enabled",
        "party": "party",
        "service_user": "service_user",
        "rate_limit": "rate_limit",
        "description": "description",
    },
    sortable={"client_name", "party", "rate_limit"},
    filterable={"client_name": TEXT_OPERATORS, "party": {"equals"}, "enabled": {"equals"}},
    default_sort=[ListSort(field="client_name")],
)


def _details(rows: list[dict[str, Any]]) -> list[ClientOut]:
    names = [row["client_name"] for row in rows]
    if not names:
        return []
    scopes: dict[str, list[str]] = {}
    # perm-bypass: the scopes of the clients the reader's permissions already listed.
    for row in frappe.get_all(
        "Integration Client Scope",
        filters={"parent": ["in", names], "parenttype": CLIENT},
        fields=["parent", "scope"],
        order_by="idx asc",
    ):
        scopes.setdefault(row.parent, []).append(row.scope)
    users = [row["service_user"] for row in rows]
    # perm-bypass: whether each listed client's service account holds a key, never the key.
    keyed = set(
        frappe.get_all(
            "User", filters={"name": ["in", users], "api_key": ["is", "set"]}, pluck="name"
        )
    )
    parties = {row["party"] for row in rows}
    # perm-bypass: the names of the listed clients' parties.
    party_names = dict(
        frappe.get_all(
            "Party",
            filters={"name": ["in", list(parties)]},
            fields=["name", "party_name"],
            as_list=True,
        )
    )
    return [
        ClientOut(
            client_name=row["client_name"],
            enabled=bool(row["enabled"]),
            party=row["party"],
            party_name=party_names.get(row["party"]),
            service_user=row["service_user"],
            rate_limit=int(row["rate_limit"] or 0),
            scopes=scopes.get(row["client_name"], []),
            description=row.get("description") or None,
            has_key=row["service_user"] in keyed,
        )
        for row in rows
    ]


def clients(query: ListQuery) -> ClientPage:
    page = CLIENTS.read(query)
    return ClientPage(items=_details(page.items), total=page.total, page=page.page)


def client(name: str) -> ClientOut:
    rows = frappe.get_list(CLIENT, filters={"name": name}, fields=list(CLIENTS.fields.values()))
    if not rows:
        raise CoreErrors.NOT_FOUND()
    return _details([dict(rows[0])])[0]


def party_options(text: str) -> PartyOptions:
    filters: list[Any] = [["status", "=", "Active"]]
    or_filters = (
        [["name", "like", f"%{text}%"], ["party_name", "like", f"%{text}%"]] if text else None
    )
    # perm-bypass: the client form chooses the party a client acts for; ids and names of at
    # most PARTY_OPTIONS active parties, for the Integration Manager (checked by the API).
    rows = frappe.get_all(
        "Party",
        filters=filters,
        or_filters=or_filters,
        fields=["name", "party_name"],
        order_by="party_name asc",
        limit=PARTY_OPTIONS,
    )
    return PartyOptions(items=[PartyOption(value=row.name, label=row.party_name) for row in rows])

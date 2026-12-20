"""Reads of the classification scheme and its authorisations, with the reader's doctype
permissions, and the choices the forms offer."""

from __future__ import annotations

from typing import Any

import frappe
from frappe.utils import getdate, today
from tcf_core.sdk import files
from tcf_core.sdk.pagination import (
    DATE_OPERATORS,
    TEXT_OPERATORS,
    ListQuery,
    ListSort,
    ListSpec,
)

from tcf_governance.classification_levels.schemas import (
    AuthorisationOut,
    AuthorisationPage,
    LevelOptions,
    LevelOut,
    LevelPage,
    Option,
    UserOption,
    UserOptions,
)

LEVEL = "Classification Level"
AUTHORISATION = "Classification Authorisation"
USER_OPTIONS = 20

LEVELS = ListSpec(
    doctype=LEVEL,
    fields={key: key for key in LevelOut.model_fields},
    sortable={"code", "label", "rank"},
    filterable={"code": TEXT_OPERATORS, "label": TEXT_OPERATORS},
    default_sort=[ListSort(field="rank")],
)

AUTHORISATIONS = ListSpec(
    doctype=AUTHORISATION,
    fields={
        "name": "name",
        "user": "user",
        "classification_level": "classification_level",
        "reason": "reason",
        "valid_from": "valid_from",
        "valid_to": "valid_to",
        "granted_by": "granted_by",
    },
    sortable={"user", "classification_level", "valid_from", "valid_to"},
    filterable={
        "user": TEXT_OPERATORS,
        "classification_level": {"equals", "notEquals"},
        "valid_from": DATE_OPERATORS,
        "valid_to": DATE_OPERATORS,
    },
    default_sort=[ListSort(field="valid_from", order="desc")],
)


def level_out(row: Any) -> LevelOut:
    return LevelOut(
        code=row.get("code"),
        label=row.get("label"),
        rank=int(row.get("rank") or 0),
        audit_reads=bool(row.get("audit_reads")),
        requires_authorisation=bool(row.get("requires_authorisation")),
        restricted_search=bool(row.get("restricted_search")),
        allowed_storage_classes=[
            line.strip()
            for line in (row.get("allowed_storage_classes") or "").splitlines()
            if line.strip()
        ],
        default_retention_class=row.get("default_retention_class") or None,
    )


def levels(query: ListQuery) -> LevelPage:
    page = LEVELS.read(query)
    return LevelPage(items=[level_out(row) for row in page.items], total=page.total, page=page.page)


def level_options() -> LevelOptions:
    # perm-bypass: the level form offers every retention class by code and label; the
    # Security Manager may not read the classes themselves (Records Manager's).
    classes = frappe.get_all("Retention Class", fields=["code", "label"], order_by="label asc")
    return LevelOptions(
        storage_classes=files.storage_classes(),
        retention_classes=[Option(value=row.code, label=row.label or row.code) for row in classes],
    )


def _active(row: dict[str, Any]) -> bool:
    on = getdate(today())
    starts = getdate(row["valid_from"])
    ends = getdate(row["valid_to"]) if row.get("valid_to") else None
    return starts <= on and (ends is None or ends >= on)


def authorisations(query: ListQuery) -> AuthorisationPage:
    page = AUTHORISATIONS.read(query)
    names = _full_names({row["user"] for row in page.items})
    return AuthorisationPage(
        items=[
            AuthorisationOut(**row, full_name=names.get(row["user"]), active=_active(row))
            for row in page.items
        ],
        total=page.total,
        page=page.page,
    )


def _full_names(users: set[str]) -> dict[str, str]:
    if not users:
        return {}
    # perm-bypass: the names of the accounts the reader's authorisations already show.
    rows = frappe.get_all(
        "User", filters={"name": ["in", list(users)]}, fields=["name", "full_name"]
    )
    return {row.name: row.full_name for row in rows if row.full_name}


def user_options(text: str) -> UserOptions:
    filters: list[Any] = [["enabled", "=", 1], ["name", "not in", ["Guest", "Administrator"]]]
    or_filters = (
        [["name", "like", f"%{text}%"], ["full_name", "like", f"%{text}%"]] if text else None
    )
    # perm-bypass: the authorisation form chooses an account; only enabled accounts' ids and
    # names, at most USER_OPTIONS, for the Security Manager (checked by the API).
    rows = frappe.get_all(
        "User",
        filters=filters,
        or_filters=or_filters,
        fields=["name", "full_name"],
        order_by="full_name asc",
        limit=USER_OPTIONS,
    )
    return UserOptions(items=[UserOption(user=row.name, full_name=row.full_name) for row in rows])

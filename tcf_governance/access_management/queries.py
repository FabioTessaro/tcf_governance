"""Reads of the accounts page: the access review from core (SEC-BASE-010), filtered in
memory, and which accounts the reader may change."""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk import access
from tcf_core.sdk.pagination import ListQuery, ListSort

from tcf_governance.access_management.constants import (
    AUTOMATIC_ROLES,
    NEVER_ASSIGNABLE,
    STANDARD_ACCOUNTS,
)
from tcf_governance.access_management.schemas import AccountOut, AccountPage
from tcf_governance.interface.settings import settings
from tcf_governance.tcf_governance_shared.lists import MemoryList, to_csv
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

TEXT = frozenset({"contains", "notContains", "startsWith", "equals", "empty", "notEmpty"})

ACCOUNTS = MemoryList(
    sortable=frozenset({"user", "full_name", "last_login", "last_active"}),
    filterable={
        "user": TEXT,
        "full_name": TEXT,
        "user_type": frozenset(),
        "enabled": frozenset(),
        "roles": frozenset(),
        "parties": frozenset(),
        "service_account": frozenset(),
    },
    default_sort=(ListSort(field="user"),),
)
EXPORT_COLUMNS = (
    "user",
    "full_name",
    "user_type",
    "enabled",
    "roles",
    "parties",
    "service_account",
    "last_login",
    "last_active",
)


def assignable() -> list[str]:
    """The roles of Governance Settings' list, sorted."""
    return sorted({row.role for row in settings().assignable_roles} - NEVER_ASSIGNABLE)


def manageable(row: dict[str, Any], assignable_roles: set[str]) -> bool:
    """Whether the current user may change ROW's account: never their own or a standard
    one, nor a service account (the Integration Manager's); for an Access Manager, only an
    account whose roles are all assignable."""
    if row["user"] in STANDARD_ACCOUNTS or row["user"] == frappe.session.user:
        return False
    if row["service_account"]:
        return False
    if SYSTEM_MANAGER in frappe.get_roles():
        return True
    return set(row["roles"]) <= assignable_roles


def _rows() -> list[dict[str, Any]]:
    roles = set(assignable())
    rows = []
    for review in access.access_review():
        row = review.model_dump()
        row["roles"] = [r for r in row["roles"] if r not in AUTOMATIC_ROLES]
        row["manageable"] = manageable(row, roles)
        rows.append(row)
    return rows


def accounts(query: ListQuery) -> AccountPage:
    items, total = ACCOUNTS.read(_rows(), query)
    return AccountPage(items=[AccountOut(**row) for row in items], total=total, page=query.page)


def account(user: str) -> AccountOut | None:
    for row in _rows():
        if row["user"] == user:
            return AccountOut(**row)
    return None


def review_csv(query: ListQuery) -> str:
    """Every account the filters match, in the table's order, as CSV."""
    return to_csv(EXPORT_COLUMNS, ACCOUNTS.matching(_rows(), query))


def role_options() -> list[str]:
    """Every role that may go on the assignable list."""
    excluded = NEVER_ASSIGNABLE | AUTOMATIC_ROLES
    names = frappe.get_list("Role", filters={"disabled": 0}, pluck="name", order_by="name asc")
    return [name for name in names if name not in excluded]

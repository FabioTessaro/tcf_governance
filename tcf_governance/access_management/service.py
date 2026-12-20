"""Changes to accounts (SEC-BASE-010): the Access Manager creates internal accounts, turns
accounts on and off and grants or revokes the assignable roles; a System Manager also edits
the assignable list.

Writes to Frappe's User happen here, after the API's role check and this module's own
checks (never one's own account, only manageable accounts, only assignable roles), with
`# perm-bypass:` reasons (BE-LAY-004): the Access Manager has no rights on User otherwise.
Core's user events audit every change (SEC-AUD-001).
"""

from __future__ import annotations

from typing import Any

import frappe
from tcf_core.sdk import access
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.access_management import queries
from tcf_governance.access_management.constants import (
    AUTOMATIC_ROLES,
    INTERNAL_ROLE,
    NEVER_ASSIGNABLE,
)
from tcf_governance.access_management.errors import AccessErrors
from tcf_governance.access_management.schemas import (
    AccountIn,
    AccountOut,
    AssignableIn,
    AssignableRoles,
    EnabledIn,
    RolesIn,
)

USER = "User"
SETTINGS = "Governance Settings"


def _check_roles(roles: set[str]) -> None:
    allowed = set(queries.assignable())
    for role in sorted(roles - allowed):
        raise AccessErrors.ROLE_NOT_ASSIGNABLE(role=role)


def _manageable(user: str) -> Any:
    """USER's account, when the current user may change it."""
    if user == frappe.session.user:
        raise AccessErrors.OWN_ACCOUNT()
    found = queries.account(user)
    if found is None:
        raise CoreErrors.NOT_FOUND()
    if not found.manageable:
        raise AccessErrors.PROTECTED_ACCOUNT()
    return frappe.get_doc(USER, user)


def _out(user: str) -> AccountOut:
    found = queries.account(user)
    if found is None:
        raise CoreErrors.NOT_FOUND()
    return found


def create_account(data: AccountIn) -> AccountOut:
    email = data.email.strip().lower()
    if frappe.db.exists(USER, email):
        raise AccessErrors.ACCOUNT_EXISTS()
    roles = set(data.roles)
    _check_roles(roles)
    doc = frappe.get_doc(
        {
            "doctype": USER,
            "email": email,
            "first_name": data.first_name,
            "last_name": data.last_name,
            "user_type": "System User",
            # The portal's set-password link replaces Frappe's welcome email (FE-SHELL-010).
            "send_welcome_email": 0,
            "roles": [{"role": role} for role in [INTERNAL_ROLE, *sorted(roles)]],
        }
    )
    # perm-bypass: the Access Manager creates internal accounts (checked by the API) with
    # only the assignable roles (checked above).
    doc.insert(ignore_permissions=True)
    if data.send_link:
        access.send_set_password_link(email)
    return _out(email)


def set_enabled(data: EnabledIn) -> AccountOut:
    doc = _manageable(data.user)
    if bool(doc.enabled) != data.enabled:
        doc.enabled = int(data.enabled)
        # perm-bypass: a manageable account (checked above), for an Access Manager.
        doc.save(ignore_permissions=True)
    return _out(data.user)


def set_roles(data: RolesIn) -> AccountOut:
    doc = _manageable(data.user)
    wanted = set(data.roles)
    _check_roles(wanted)
    allowed = set(queries.assignable())
    held = {row.role for row in doc.get("roles")}
    removed = (held & allowed) - wanted
    added = wanted - held
    if removed or added:
        doc.set("roles", [row for row in doc.get("roles") if row.role not in removed])
        for role in sorted(added):
            doc.append("roles", {"role": role})
        # perm-bypass: only assignable roles of a manageable account (checked above).
        doc.save(ignore_permissions=True)
    return _out(data.user)


def send_link(user: str) -> None:
    _manageable(user)
    access.send_set_password_link(user)


def checked_assignable(rows: list[Any]) -> list[Any]:
    """Governance Settings' rows, each role once; never a role that manages access."""
    seen: set[str] = set()
    kept = []
    for row in rows:
        if row.role in NEVER_ASSIGNABLE | AUTOMATIC_ROLES:
            raise AccessErrors.ROLE_NEVER_ASSIGNABLE(role=row.role)
        if row.role not in seen:
            seen.add(row.role)
            kept.append(row)
    return kept


def save_assignable(data: AssignableIn) -> AssignableRoles:
    doc = frappe.get_doc(SETTINGS, SETTINGS)
    doc.set("assignable_roles", [{"role": role} for role in data.roles])
    doc.save()  # Frappe's permissions: System Manager
    return AssignableRoles(roles=queries.assignable())

"""Changes to the party directory. Frappe's permissions decide who may save parties and
memberships (Party Manager), core's controllers check them (DOM-PTY-*), and core's change
audit records each save (SEC-AUD-001). Inviting someone creates their external account here,
with a `# perm-bypass:` reason (BE-LAY-004)."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, getdate, today
from tcf_core.sdk import access
from tcf_core.sdk.errors import CoreErrors, FieldError, FieldErrors

from tcf_governance.party_directory import queries
from tcf_governance.party_directory.constants import PARTY, PARTY_MEMBER
from tcf_governance.party_directory.schemas import MemberIn, PartyIn, PartyOut


def save_party(data: PartyIn) -> PartyOut:
    values = data.model_dump(exclude={"name"}, mode="json")
    if data.name is None:
        doc = frappe.get_doc({"doctype": PARTY, **values}).insert()
    else:
        if not frappe.db.exists(PARTY, data.name):
            raise CoreErrors.NOT_FOUND()
        doc = frappe.get_doc(PARTY, data.name)
        doc.update(values)
        doc.save()
    return queries.party(doc.name)


def add_member(data: MemberIn) -> PartyOut:
    user, invited = _account(data)
    frappe.get_doc(
        {
            "doctype": PARTY_MEMBER,
            "party": data.party,
            "user": user,
            "member_role": data.member_role,
            "is_primary": int(data.is_primary),
            "valid_from": data.valid_from or today(),
        }
    ).insert()
    if invited:
        access.send_set_password_link(user)
    return queries.party(data.party)


def _account(data: MemberIn) -> tuple[str, bool]:
    """The member's account and whether it was made now."""
    if data.user:
        return data.user, False
    if not data.email or not data.first_name:
        field = "email" if not data.email else "first_name"
        raise CoreErrors.VALIDATION_FAILED(fields=[FieldError(field, FieldErrors.REQUIRED.code)])
    email = data.email.strip().lower()
    if frappe.db.exists("User", email):
        # An existing account: core's membership check says whether it may join.
        return email, False
    # perm-bypass: the Party Manager invites an external person to a party they manage
    # (checked by the API); a Website User, never with Desk access (SEC-MOD-003).
    frappe.get_doc(
        {
            "doctype": "User",
            "email": email,
            "first_name": data.first_name,
            "last_name": data.last_name,
            "user_type": "Website User",
            "send_welcome_email": 0,
        }
    ).insert(ignore_permissions=True)
    return email, True


def end_member(name: str) -> PartyOut:
    """End a membership now, as revoking an authorisation does: a running one ended
    yesterday stays in the history; one from today or later never ran and is removed (core's
    change audit keeps it). One already ended stays as it is."""
    if not frappe.db.exists(PARTY_MEMBER, name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(PARTY_MEMBER, name)
    party = doc.party
    on = getdate(today())
    if doc.valid_to and getdate(doc.valid_to) < on:
        return queries.party(party)
    if doc.valid_from and getdate(doc.valid_from) >= on:
        doc.delete()
    else:
        doc.valid_to = add_days(on, -1)
        doc.save()
    return queries.party(party)

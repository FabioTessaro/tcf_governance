"""Changes to integration clients. Frappe's permissions decide who may save a client
(Integration Manager); core's controller checks its scopes and service account (BE-API-011,
012), core's change audit records each save, and core's sdk rotates and revokes keys, audited
(SEC-AUD-001).

A new client gets its service account here: an external account of the client's party that
no person signs in with. Creating it and its membership takes `# perm-bypass:` reasons
(BE-LAY-004): the Integration Manager has no rights on User or Party Member otherwise.
"""

from __future__ import annotations

import re

import frappe
from tcf_core.sdk import integration
from tcf_core.sdk.errors import CoreErrors

from tcf_governance.integration_clients import queries
from tcf_governance.integration_clients.constants import CLIENT, PARTY_MEMBER, SERVICE_SUBDOMAIN
from tcf_governance.integration_clients.errors import ClientErrors
from tcf_governance.integration_clients.schemas import ClientIn, ClientOut, Credentials, KeyIn


def _scopes(scopes: list[str]) -> list[dict[str, str]]:
    return [{"scope": scope} for scope in scopes]


def _service_account(client_name: str, party: str) -> str:
    local = re.sub(r"[^a-z0-9]+", "-", client_name.lower()).strip("-") or "client"
    email = f"{local}@{SERVICE_SUBDOMAIN}.{frappe.local.site}"
    if not frappe.db.exists("User", email):
        # perm-bypass: a new client's service account (the API checked the Integration
        # Manager): a Website User without a password or Desk access.
        frappe.get_doc(
            {
                "doctype": "User",
                "email": email,
                "first_name": client_name,
                "user_type": "Website User",
                "send_welcome_email": 0,
            }
        ).insert(ignore_permissions=True)
    if not frappe.db.exists(PARTY_MEMBER, {"user": email, "party": party}):
        # perm-bypass: the service account acts for the client's party alone (BE-API-011).
        frappe.get_doc({"doctype": PARTY_MEMBER, "user": email, "party": party}).insert(
            ignore_permissions=True
        )
    return email


def create_client(data: ClientIn) -> ClientOut:
    if frappe.db.exists(CLIENT, data.client_name):
        raise ClientErrors.CLIENT_EXISTS()
    frappe.has_permission(CLIENT, "create", throw=True)
    user = _service_account(data.client_name, data.party)
    frappe.get_doc(
        {
            "doctype": CLIENT,
            "client_name": data.client_name,
            "enabled": int(data.enabled),
            "party": data.party,
            "service_user": user,
            "rate_limit": data.rate_limit,
            "description": data.description,
            "scopes": _scopes(data.scopes),
        }
    ).insert()
    return queries.client(data.client_name)


def update_client(data: ClientIn) -> ClientOut:
    if not frappe.db.exists(CLIENT, data.client_name):
        raise CoreErrors.NOT_FOUND()
    doc = frappe.get_doc(CLIENT, data.client_name)
    if doc.party != data.party:
        raise ClientErrors.PARTY_FIXED()
    doc.update(
        {
            "enabled": int(data.enabled),
            "rate_limit": data.rate_limit,
            "description": data.description,
        }
    )
    doc.set("scopes", _scopes(data.scopes))
    doc.save()
    return queries.client(data.client_name)


def rotate_key(data: KeyIn) -> Credentials:
    made = integration.rotate_key(data.client, data.reason)
    return Credentials(client=made.client, api_key=made.api_key, api_secret=made.api_secret)


def revoke_key(data: KeyIn) -> ClientOut:
    integration.revoke_key(data.client, data.reason)
    return queries.client(data.client)

"""Integration clients (BE-API-011…013): core's doctypes, managed here by the Integration
Manager. No doctypes of its own."""

CLIENT = "Integration Client"
PARTY_MEMBER = "Party Member"
# A client's service account: an external account no person signs in with, at
# <client>@<SERVICE_SUBDOMAIN>.<site>. Frappe refuses `.invalid` addresses outside tests.
SERVICE_SUBDOMAIN = "clients"

NO_PERSONAL_DATA: frozenset[str] = frozenset()

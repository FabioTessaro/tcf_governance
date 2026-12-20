"""Error codes of the integration clients page (guide 30, BE-API-011)."""

from frappe.utils.translations import N_
from tcf_core.sdk.errors import ErrorCatalog, ErrorCode


class ClientErrors(ErrorCatalog):
    namespace = "tcf_governance.integrations"

    CLIENT_EXISTS = ErrorCode(409, N_("A client with this name already exists."))
    # Its service account belongs to that party alone (BE-API-011).
    PARTY_FIXED = ErrorCode(422, N_("A client's party cannot change: create a new client."))

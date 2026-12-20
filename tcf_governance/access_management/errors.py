"""Error codes of the accounts page (guide 30, SEC-BASE-010)."""

from frappe.utils.translations import N_
from pydantic import BaseModel, ConfigDict
from tcf_core.sdk.errors import ErrorCatalog, ErrorCode


class RoleRef(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: str


class AccessErrors(ErrorCatalog):
    namespace = "tcf_governance.access"

    # Only the roles of Governance Settings' list.
    ROLE_NOT_ASSIGNABLE = ErrorCode(403, N_("{role} is not a role you can assign here."), RoleRef)
    # The list never holds the roles that manage access.
    ROLE_NEVER_ASSIGNABLE = ErrorCode(
        422, N_("{role} cannot be assigned from the portal."), RoleRef
    )
    # Nobody changes their own access here.
    OWN_ACCOUNT = ErrorCode(403, N_("You cannot change your own account here."))
    # An account holding a role outside the list: a System Manager's.
    PROTECTED_ACCOUNT = ErrorCode(403, N_("Only a System Manager can change this account."))
    ACCOUNT_EXISTS = ErrorCode(409, N_("An account with this email address already exists."))

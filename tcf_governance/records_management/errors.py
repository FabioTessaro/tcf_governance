"""Error codes of the records pages (guide 30, guide 304)."""

from frappe.utils.translations import N_
from tcf_core.sdk.errors import ErrorCatalog, ErrorCode


class RecordsPageErrors(ErrorCatalog):
    namespace = "tcf_governance.records"

    CLASS_EXISTS = ErrorCode(409, N_("A retention class with this code already exists."))
    CLASS_IN_USE = ErrorCode(
        409, N_("This retention class is in use by doctypes, file policies or holds.")
    )

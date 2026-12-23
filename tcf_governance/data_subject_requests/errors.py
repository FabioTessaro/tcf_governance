"""Error codes of data-subject requests (guide 30, SEC-PRIV-004)."""

from frappe.utils.translations import N_
from tcf_core.sdk.errors import ErrorCatalog, ErrorCode


class RequestErrors(ErrorCatalog):
    namespace = "tcf_governance.privacy"

    WRONG_STATUS = ErrorCode(409, N_("This request cannot do that in its current status."))
    OWN_REQUEST = ErrorCode(
        403, N_("This is your own request: another Data Protection Officer handles it.")
    )
    SUBJECT_REQUIRED = ErrorCode(
        422, N_("Say whose data this is: an account or a party, or search by hand.")
    )
    NO_SUBJECT = ErrorCode(
        409, N_("This person has no account or party: search their data by hand.")
    )
    ALREADY_OPEN = ErrorCode(409, N_("You already have an open request of this kind."))
    EXTENSION_TOO_LATE = ErrorCode(
        409, N_("A request can only be extended within the first month after it was received.")
    )
    ALREADY_EXTENDED = ErrorCode(409, N_("This request has already been extended."))
    REPRESENTATIVE_EVIDENCE = ErrorCode(
        422, N_("Name the representative and say what proves they may act for the person.")
    )
    NOT_A_PERSON = ErrorCode(
        422, N_("This party is an organisation: data protection rights belong to people.")
    )
    RECIPIENTS_REQUIRED = ErrorCode(
        422, N_("Say who received the data and was told, or that nobody did.")
    )
    REQUESTER_NOT_TOLD = ErrorCode(
        422, N_("The requester has no e-mail address: tell them by other means and say when.")
    )
    NOT_EXPORTED = ErrorCode(409, N_("The export is not ready yet."))
    NOT_RESTRICTED = ErrorCode(409, N_("Processing of this person's data is not restricted."))

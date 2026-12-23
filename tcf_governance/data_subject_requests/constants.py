"""Data-subject requests (SEC-PRIV-004, GDPR Art. 12–22): constants."""

from tcf_core.sdk.privacy import Inventory, PersonalField
from tcf_core.sdk.records import Retention

REQUEST = "Data Subject Request"
REQUEST_RECORD = "Data Subject Request Record"
REQUEST_FILE = "Data Subject Request File"
REQUEST_EVENT = "Data Subject Request Event"

# Request types (GDPR Art. 15–21); objections and automated decisions (Art. 21, 22) are
# "Other", handled by hand.
ACCESS = "Access"
PORTABILITY = "Portability"
RECTIFICATION = "Rectification"
ERASURE = "Erasure"
RESTRICTION = "Restriction"
OTHER = "Other"
TYPES = (ACCESS, PORTABILITY, RECTIFICATION, ERASURE, RESTRICTION, OTHER)

# Statuses. The clock runs from RECEIVED; AWAITING_REQUESTER pauses it, only while the
# requester's identity is being confirmed (GDPR Art. 12(6)).
RECEIVED = "Received"
VERIFYING = "Verifying identity"
AWAITING = "Awaiting requester"
IN_REVIEW = "In review"
IN_PROGRESS = "In progress"
RESPONSE_SENT = "Response sent"
CLOSED = "Closed"
REJECTED = "Rejected"
WITHDRAWN = "Withdrawn"
OPEN_STATES = frozenset({RECEIVED, VERIFYING, AWAITING, IN_REVIEW, IN_PROGRESS})
ENDED_STATES = frozenset({CLOSED, REJECTED, WITHDRAWN})

# Identity checks. A signed-in portal request needs none.
SIGNED_IN = "Signed in to the portal"
IDENTITY_METHODS = (SIGNED_IN, "Known contact details", "Document shown, not kept", "Other")

# Reasons a record is kept from an erasure (GDPR Art. 17(3)).
EXEMPTIONS = ("Legal retention", "Legal claims", "Third-party rights", "Legal hold")

# Deadlines (GDPR Art. 12(3)): one month from receipt, extendable by two more, if the requester
# is told within the first month. The Data Protection Officer is reminded on these days.
DEADLINE_MONTHS = 1
EXTENSION_MONTHS = 2
REMINDER_DAYS = (20, 25)

# Exports are kept this many days after the response, then removed.
EXPORT_KEPT_DAYS = 30
EXPORT_CLASS_CODE = "data-subject-export"
EXPORT_CLASS = {
    "code": EXPORT_CLASS_CODE,
    "label": "Data-subject exports",
    "description": "Exports sent to people who asked for their data (SEC-PRIV-004)",
    "period_unit": "months",
    "retention_period": 1,
    "trigger": "creation",
    "disposition": "destroy",
}
# Core's class of requests and restrictions: three years after closure.
REQUEST_CLASS_CODE = "data-subject-request"

# Personal data (SEC-PRIV-001, guide 305). A request is evidence of how it was handled
# (GDPR Art. 5(2)); an erased account's id is replaced by its pseudonym.
_EVIDENCE = "Evidence that the request was handled (GDPR Art. 5(2)), kept three years"
PERSONAL_DATA = {
    REQUEST: Inventory(
        purpose="People's requests about their personal data, and how they were answered",
        legal_basis="legal_obligation",
        fields={
            "user": PersonalField(category="identification", subject="user"),
            "party": PersonalField(category="identification", subject="party"),
            "handler": PersonalField(category="identification", subject="user"),
            "requester_name": PersonalField(category="identification"),
            "requester_email": PersonalField(category="contact"),
            "representative_name": PersonalField(category="identification"),
            "authority_evidence": PersonalField(category="free_text"),
            "identity_note": PersonalField(category="free_text"),
            "details": PersonalField(category="free_text"),
            "manual_search": PersonalField(category="free_text"),
            "response_summary": PersonalField(category="free_text"),
            "recipients_note": PersonalField(category="free_text"),
            "close_reason": PersonalField(category="free_text"),
        },
        erasure="retain",
        erasure_reason=_EVIDENCE,
    ),
    REQUEST_RECORD: Inventory(
        purpose="The records found for a request and what happened to them",
        legal_basis="legal_obligation",
        fields={
            "rectified_by": PersonalField(category="identification", subject="user"),
            "exemption_note": PersonalField(category="free_text"),
        },
        erasure="retain",
        erasure_reason=_EVIDENCE,
    ),
    REQUEST_EVENT: Inventory(
        purpose="The timeline of a request",
        legal_basis="legal_obligation",
        fields={
            "by_user": PersonalField(category="identification", subject="user"),
            "note": PersonalField(category="free_text"),
        },
        erasure="retain",
        erasure_reason=_EVIDENCE,
    ),
}
NO_PERSONAL_DATA = frozenset({REQUEST_FILE})

# Retention (SEC-REC-001): a request is a controlled record from the start.
RETENTION = {REQUEST: Retention(retention_class=REQUEST_CLASS_CODE, declared_at="creation")}

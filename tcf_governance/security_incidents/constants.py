"""Security incidents (guide 309, SEC-INC-001…004): core's Security Incident, handled here by
the Security Manager and the Data Protection Officer. No doctypes of its own."""

INCIDENT = "Security Incident"
OPEN_STATES = frozenset({"Candidate", "Open", "Contained"})

# The reporting milestones: each deadline with the field recording when it was met.
MILESTONES = (
    ("breach_notification_due", "authority_notified_on"),
    ("early_warning_due", "early_warning_sent_on"),
    ("notification_due", "notification_sent_on"),
    ("final_report_due", "final_report_sent_on"),
    ("cra_early_warning_due", "cra_early_warning_sent_on"),
    ("cra_notification_due", "cra_notification_sent_on"),
    ("cra_final_report_due", "cra_final_report_sent_on"),
)

NO_PERSONAL_DATA: frozenset[str] = frozenset()

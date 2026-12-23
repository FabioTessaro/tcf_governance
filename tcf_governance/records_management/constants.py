"""Records management (guide 304): core's retention classes and legal holds, kept here by the
Records Manager. No doctypes of its own; no disposition yet (SEC-REC-003)."""

RETENTION_CLASS = "Retention Class"
LEGAL_HOLD = "Legal Hold"
DEFAULT_CLASS = "core-default"

NO_PERSONAL_DATA: frozenset[str] = frozenset()

"""Platform settings (DOM-SET-001…004, DOM-CAP-004): Core Settings' level-0 values, edited
by the Platform Administrator. No doctypes of its own."""

CORE_SETTINGS = "Core Settings"
# Core raises a shorter session lifetime to its minimum (SEC-BASE-003); a week is the most.
SESSION_MINUTES_MIN = 15
SESSION_MINUTES_MAX = 7 * 24 * 60

NO_PERSONAL_DATA: frozenset[str] = frozenset()

"""File controls (BE-FILE-006, guide 208 §4): core's file policies, tightened in Core
Settings, and the files the antivirus holds back. No doctypes of its own."""

CORE_SETTINGS = "Core Settings"
TIGHTENING = "file_policy_tightening"

NO_PERSONAL_DATA: frozenset[str] = frozenset()

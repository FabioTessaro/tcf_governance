"""Governance Settings: runtime settings of the governance app, read through
`tcf_governance.interface.settings`."""

from frappe.model.document import Document

from tcf_governance.access_management import service
from tcf_governance.interface.settings import settings


class GovernanceSettings(Document):  # type: ignore[misc]  # Frappe is untyped
    def validate(self) -> None:
        # Never System Manager or Access Manager, each role once (SEC-BASE-010).
        self.set("assignable_roles", service.checked_assignable(list(self.get("assignable_roles"))))

    def on_update(self) -> None:
        settings.clear()

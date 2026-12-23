"""Install the retention class of data-subject exports (SEC-REC-001), when missing. A Records
Manager may change it later: it is never overwritten."""

import frappe

from tcf_governance.data_subject_requests.constants import EXPORT_CLASS, EXPORT_CLASS_CODE


def execute() -> None:
    if not frappe.db.exists("Retention Class", EXPORT_CLASS_CODE):
        doc = frappe.get_doc({"doctype": "Retention Class", **EXPORT_CLASS})
        # perm-bypass: runs during install and migrate, as the system.
        doc.insert(ignore_permissions=True)

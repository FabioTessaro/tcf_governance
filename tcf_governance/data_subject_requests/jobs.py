"""Background and daily jobs of data-subject requests (BE-ASYNC-001, 002, 004)."""

from __future__ import annotations

from tcf_governance.data_subject_requests import service


def export(name: str) -> None:
    """The request's export (access, portability): enqueued by `service.execute`."""
    service.run_export(name)


def erase(name: str) -> None:
    """The request's erasure: enqueued by `service.execute`."""
    service.run_erasure(name)


def daily() -> None:
    """Reminders at 20 and 25 days; exports removed after their keeping period."""
    service.remind()
    service.remove_exports()

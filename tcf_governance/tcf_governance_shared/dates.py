"""Moments from the portal (shared by the data-subject requests and security incidents).

The portal's date-time pickers send instants in UTC ("2026-12-20T09:30:00Z"); Frappe stores
the site's local time without a zone. An aware value is converted to the site's time zone."""

from __future__ import annotations

from datetime import UTC, datetime

from frappe.utils import convert_utc_to_system_timezone


def local(value: datetime | None) -> datetime | None:
    """VALUE in the site's time zone, without a zone; None stays None."""
    if value is None or value.tzinfo is None:
        return value
    utc = value.astimezone(UTC).replace(tzinfo=None)
    converted: datetime = convert_utc_to_system_timezone(utc)
    return converted.replace(tzinfo=None)

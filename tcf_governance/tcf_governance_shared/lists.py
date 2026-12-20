"""Lists the sdk returns whole (the access review): the portal's list query applied in
memory, with the same checks and meanings as `ListSpec` (BE-API-034).

TODO(core): `ListSpec` reads doctypes only; an in-memory counterpart is a candidate for
`sdk.pagination` once another app needs one (flagged in the phase 2 pull request).
"""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from tcf_core.sdk.errors import CoreErrors, FieldError, FieldErrors
from tcf_core.sdk.pagination import ListCondition, ListQuery, ListSort

Row = Mapping[str, Any]


@dataclass(frozen=True)
class MemoryList:
    """Which keys a query may sort and filter, and with which operators; a key whose value
    is a list matches `values` when any of its items does."""

    sortable: frozenset[str]
    filterable: Mapping[str, frozenset[str]]
    default_sort: tuple[ListSort, ...] = field(default_factory=tuple)

    def read(self, rows: Iterable[Row], query: ListQuery) -> tuple[list[Row], int]:
        """The rows of QUERY's page, and how many match."""
        found = self.matching(rows, query)
        start = (query.page - 1) * query.rows
        return found[start : start + query.rows], len(found)

    def matching(self, rows: Iterable[Row], query: ListQuery) -> list[Row]:
        """Every row QUERY's filters match, in its order (an export)."""
        self._check(query)
        found = [row for row in rows if self._matches(row, query)]
        for sort in reversed(query.sort or list(self.default_sort)):
            found.sort(key=_sort_key(sort.field), reverse=sort.order == "desc")
        return found

    def _check(self, query: ListQuery) -> None:
        errors: list[FieldError] = []
        invalid = FieldErrors.INVALID_CHOICE.code
        for i, sort in enumerate(query.sort):
            if sort.field not in self.sortable:
                errors.append(FieldError(f"sort.{i}.field", invalid))
        for key, spec in query.filters.items():
            allowed = self.filterable.get(key)
            if allowed is None:
                errors.append(FieldError(f"filters.{key}", invalid))
                continue
            for i, condition in enumerate(spec.conditions or []):
                if condition.operator not in allowed:
                    errors.append(FieldError(f"filters.{key}.conditions.{i}.operator", invalid))
        if errors:
            raise CoreErrors.VALIDATION_FAILED(fields=errors)

    def _matches(self, row: Row, query: ListQuery) -> bool:
        for key, spec in query.filters.items():
            value = row.get(key)
            if spec.values is not None and not _one_of(value, spec.values):
                return False
            results = [_condition(value, c) for c in spec.conditions or []]
            if results and not (all(results) if spec.join == "and" else any(results)):
                return False
        return True


def _sort_key(key: str) -> Callable[[Row], tuple[bool, Any]]:
    # Empty values last in ascending order, as the database sorts them first.
    def sort_key(row: Row) -> tuple[bool, Any]:
        value = row.get(key)
        text = value.lower() if isinstance(value, str) else value
        return (value is None, "" if value is None else text)

    return sort_key


def _one_of(value: Any, values: Sequence[Any]) -> bool:
    if isinstance(value, list):
        return any(item in values for item in value)
    return value in values


def _condition(value: Any, c: ListCondition) -> bool:
    if c.operator == "empty":
        return value in (None, "", [])
    if c.operator == "notEmpty":
        return value not in (None, "", [])
    text, wanted = str(value or "").lower(), str(c.value or "").lower()
    checks: dict[str, Callable[[], bool]] = {
        "contains": lambda: wanted in text,
        "notContains": lambda: wanted not in text,
        "startsWith": lambda: text.startswith(wanted),
        "endsWith": lambda: text.endswith(wanted),
        "equals": lambda: text == wanted,
        "notEquals": lambda: text != wanted,
    }
    check = checks.get(c.operator)
    return check() if check else True


def to_csv(columns: Sequence[str], rows: Iterable[Mapping[str, Any]]) -> str:
    """ROWS as CSV under COLUMNS; lists and objects as JSON text, and text a spreadsheet would
    run as a formula starting with a quote (as core's audit export)."""
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([_cell(row.get(column)) for column in columns])
    return out.getvalue()


def _cell(value: Any) -> str:
    if value is None:
        return ""
    text = json.dumps(value, ensure_ascii=False) if isinstance(value, dict | list) else str(value)
    return f"'{text}" if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text

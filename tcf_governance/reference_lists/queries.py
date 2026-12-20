"""Reads of the party reference lists, with the reader's doctype permissions."""

from __future__ import annotations

from tcf_core.sdk.pagination import TEXT_OPERATORS, ListQuery, ListSort, ListSpec

from tcf_governance.reference_lists.schemas import (
    IdentifierTypeOut,
    IdentifierTypePage,
    PartyTypeOut,
    PartyTypePage,
)

PARTY_TYPE = "Party Type"
IDENTIFIER_TYPE = "Identifier Type"

PARTY_TYPES = ListSpec(
    doctype=PARTY_TYPE,
    fields={key: key for key in PartyTypeOut.model_fields},
    sortable={"code", "label", "is_active"},
    filterable={"code": TEXT_OPERATORS, "label": TEXT_OPERATORS, "is_active": {"equals"}},
    default_sort=[ListSort(field="label")],
)

IDENTIFIER_TYPES = ListSpec(
    doctype=IDENTIFIER_TYPE,
    fields={key: key for key in IdentifierTypeOut.model_fields},
    sortable={"code", "label"},
    filterable={"code": TEXT_OPERATORS, "label": TEXT_OPERATORS},
    default_sort=[ListSort(field="label")],
)


def party_types(query: ListQuery) -> PartyTypePage:
    page = PARTY_TYPES.read(query)
    return PartyTypePage(
        items=[PartyTypeOut(**row) for row in page.items], total=page.total, page=page.page
    )


def identifier_types(query: ListQuery) -> IdentifierTypePage:
    page = IDENTIFIER_TYPES.read(query)
    return IdentifierTypePage(
        items=[IdentifierTypeOut(**row) for row in page.items], total=page.total, page=page.page
    )

"""Portal API of data-subject requests (BE-API-011…013; SEC-PRIV-004): the Data Protection
Officer records and answers them, System Manager too; the Auditor reads them without who
asks; everyone signed in asks about their own data on the "My data" page."""

from __future__ import annotations

from tcf_core.sdk.api import portal_api
from tcf_core.sdk.pagination import ListQuery
from tcf_core.sdk.roles import AUDITOR, DATA_PROTECTION_OFFICER

from tcf_governance.data_subject_requests import queries, service
from tcf_governance.data_subject_requests.schemas import (
    CloseIn,
    ExecuteIn,
    ExemptionIn,
    ExportLink,
    ExtendIn,
    FileChoiceIn,
    IdentityIn,
    LiftIn,
    MyRequest,
    MyRequestIn,
    MyRequests,
    NameIn,
    NoteIn,
    NotesIn,
    ReasonIn,
    RejectIn,
    RequestIn,
    RequestOut,
    RequestPage,
    ResponseIn,
    RowIn,
    SubjectOptions,
    SubjectSearch,
)
from tcf_governance.tcf_governance_shared.roles import SYSTEM_MANAGER

HANDLERS = (DATA_PROTECTION_OFFICER, SYSTEM_MANAGER)
READERS = (*HANDLERS, AUDITOR)
EVERYONE: tuple[str, ...] = ()  # anyone signed in


def _out(name: str) -> RequestOut:
    return queries.request(name)


@portal_api(roles=READERS)
def requests(data: ListQuery) -> RequestPage:
    return queries.requests(data)


@portal_api(roles=READERS)
def request(data: NameIn) -> RequestOut:
    return queries.request(data.name)


@portal_api(roles=HANDLERS)
def subjects(data: SubjectSearch) -> SubjectOptions:
    return queries.subject_options(data.kind, data.text)


@portal_api(roles=HANDLERS, write=True)
def create_request(data: RequestIn) -> RequestOut:
    return _out(service.create(data).name)


@portal_api(roles=HANDLERS, write=True)
def update_notes(data: NotesIn) -> RequestOut:
    return _out(service.update_notes(data).name)


@portal_api(roles=HANDLERS, write=True)
def ask_requester(data: NoteIn) -> RequestOut:
    return _out(service.ask_requester(data).name)


@portal_api(roles=HANDLERS, write=True)
def resume(data: NoteIn) -> RequestOut:
    return _out(service.resume(data).name)


@portal_api(roles=HANDLERS, write=True)
def verify_identity(data: IdentityIn) -> RequestOut:
    return _out(service.verify_identity(data).name)


@portal_api(roles=HANDLERS, write=True, rate="expensive")
def locate(data: NameIn) -> RequestOut:
    return _out(service.locate(data).name)


@portal_api(roles=HANDLERS, write=True)
def set_exemption(data: ExemptionIn) -> RequestOut:
    return _out(service.set_exemption(data).name)


@portal_api(roles=HANDLERS, write=True)
def choose_file(data: FileChoiceIn) -> RequestOut:
    return _out(service.choose_file(data).name)


@portal_api(roles=HANDLERS, write=True, rate="expensive")
def execute(data: ExecuteIn) -> RequestOut:
    return _out(service.execute(data).name)


@portal_api(roles=HANDLERS, write=True)
def mark_rectified(data: RowIn) -> RequestOut:
    return _out(service.mark_rectified(data).name)


@portal_api(roles=HANDLERS, write=True)
def restrict(data: NoteIn) -> RequestOut:
    return _out(service.restrict(data).name)


@portal_api(roles=HANDLERS, write=True)
def lift_restriction(data: LiftIn) -> RequestOut:
    return _out(service.lift_restriction(data).name)


@portal_api(roles=HANDLERS, write=True)
def extend(data: ExtendIn) -> RequestOut:
    return _out(service.extend(data).name)


@portal_api(roles=HANDLERS, write=True)
def send_response(data: ResponseIn) -> RequestOut:
    return _out(service.send_response(data).name)


@portal_api(roles=HANDLERS, write=True)
def close(data: CloseIn) -> RequestOut:
    return _out(service.close(data).name)


@portal_api(roles=HANDLERS, write=True)
def reject(data: RejectIn) -> RequestOut:
    return _out(service.reject(data).name)


@portal_api(roles=HANDLERS, write=True)
def withdraw(data: ReasonIn) -> RequestOut:
    return _out(service.withdraw(data).name)


@portal_api(roles=HANDLERS)
def export_link(data: NameIn) -> ExportLink:
    return service.export_link(data.name, own=False)


@portal_api(roles=EVERYONE)
def my_requests() -> MyRequests:
    return queries.my_requests()


@portal_api(roles=EVERYONE, write=True, rate="expensive")
def create_my_request(data: MyRequestIn) -> MyRequest:
    service.create_mine(data)
    return queries.my_requests().items[0]


@portal_api(roles=EVERYONE, write=True)
def withdraw_my_request(data: NameIn) -> MyRequests:
    service.withdraw_mine(data)
    return queries.my_requests()


@portal_api(roles=EVERYONE)
def my_export_link(data: NameIn) -> ExportLink:
    return service.export_link(data.name, own=True)

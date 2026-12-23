"""Data-subject requests (SEC-PRIV-004; GDPR Art. 12–22): the workflow and its edge cases."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, now_datetime
from tcf_core.sdk import privacy
from tcf_core.sdk.errors import AppError
from tcf_core.sdk.privacy import DataSubject
from tcf_core.sdk.roles import AUDITOR, DATA_PROTECTION_OFFICER
from tcf_core.sdk.testing import make_member, make_party, make_user

from tcf_governance.data_subject_requests import queries, service
from tcf_governance.data_subject_requests.constants import REQUEST
from tcf_governance.data_subject_requests.schemas import (
    CloseIn,
    ExecuteIn,
    ExemptionIn,
    ExtendIn,
    IdentityIn,
    LiftIn,
    MyRequestIn,
    NameIn,
    NoteIn,
    RejectIn,
    RequestIn,
    ResponseIn,
    RowIn,
)

DPO = "t-gov-dsr-dpo@example.com"
OTHER_DPO = "t-gov-dsr-dpo2@example.com"
AUDITOR_USER = "t-gov-dsr-auditor@example.com"
PERSON = "t-gov-dsr-person@example.com"


def request(**values: Any) -> RequestIn:
    base: dict[str, Any] = {
        "request_type": "Access",
        "channel": "Email",
        "subject_kind": "user",
        "user": PERSON,
        "requester_name": "T Person",
    }
    return RequestIn(**{**base, **values})


class RequestCase(IntegrationTestCase):  # type: ignore[misc]  # Frappe is untyped
    def setUp(self) -> None:
        frappe.set_user("Administrator")
        make_user(DPO, roles=[DATA_PROTECTION_OFFICER])
        make_user(OTHER_DPO, roles=[DATA_PROTECTION_OFFICER])
        make_user(AUDITOR_USER, roles=[AUDITOR])
        make_user(PERSON, website_user=True)
        self.party = make_party("T Gov Dsr Supplier")
        self.member = make_member(PERSON, self.party)
        frappe.set_user(DPO)

    def tearDown(self) -> None:
        frappe.set_user("Administrator")
        frappe.db.rollback()  # core clears its restriction cache on rollback

    def assertCode(self, code: str, action: Any) -> None:  # noqa: N802
        with self.assertRaises(AppError) as caught:
            action()
        self.assertEqual(caught.exception.code.code, code)

    def reviewed(self, **values: Any) -> Any:
        doc = service.create(request(**values))
        return service.verify_identity(
            IdentityIn(name=doc.name, method="Known contact details", note="Known address")
        )


class TestWorkflow(RequestCase):
    def test_sec_priv_004_a_request_is_due_one_month_after_receipt(self) -> None:
        doc = service.create(request(received_on=now_datetime() - timedelta(days=3)))
        self.assertEqual(doc.status, "Received")
        self.assertEqual(doc.handler, DPO)
        self.assertEqual(doc.requester_email, PERSON)  # the account's address
        self.assertEqual(
            getdate(doc.due_on),
            getdate(frappe.utils.add_months(getdate(doc.received_on), 1)),
        )

    def test_sec_priv_004_waiting_for_the_requester_pauses_the_clock(self) -> None:
        doc = service.create(request(received_on=now_datetime() - timedelta(days=10)))
        doc = service.ask_requester(NoteIn(name=doc.name, note="Confirm your address"))
        self.assertEqual(doc.status, "Awaiting requester")
        frappe.db.set_value(
            "Data Subject Request", doc.name, "paused_since", add_days(now_datetime(), -4)
        )
        doc = service.resume(NoteIn(name=doc.name))
        self.assertEqual(doc.paused_days, 4)
        self.assertEqual(
            getdate(doc.due_on),
            getdate(add_days(frappe.utils.add_months(getdate(doc.received_on), 1), 4)),
        )

    def test_sec_priv_004_an_access_request_is_exported_and_answered(self) -> None:
        doc = self.reviewed()
        doc = service.locate(NameIn(name=doc.name))
        self.assertIn(
            ("Party Member", self.member), {(r.ref_doctype, r.ref_name) for r in doc.records}
        )
        doc = service.execute(ExecuteIn(name=doc.name, export_format="json"))
        self.assertEqual(doc.status, "In progress")
        self.assertCode(
            "tcf_governance.privacy.not_exported",
            lambda: service.send_response(ResponseIn(name=doc.name, summary="x", channel="Portal")),
        )
        service.run_export(doc.name)
        doc = service.load(doc.name)
        self.assertTrue(doc.export_file)
        self.assertEqual({r.outcome for r in doc.records}, {"exported"})
        export = frappe.get_doc("File", doc.export_file)
        self.assertFalse(frappe.has_permission("File", "read", doc=export, user=doc.user))
        doc = service.send_response(
            ResponseIn(name=doc.name, summary="Here is your data", channel="Portal")
        )
        self.assertEqual(doc.status, "Response sent")
        # The person downloads their export, and nothing else of the request (SEC-PRIV-007).
        self.assertTrue(frappe.has_permission("File", "read", doc=export, user=doc.user))
        self.assertFalse(frappe.has_permission(REQUEST, "read", doc=doc, user=doc.user))
        doc = service.close(CloseIn(name=doc.name))
        self.assertEqual(doc.status, "Closed")

    def test_sec_priv_004_an_erasure_keeps_exempt_records(self) -> None:
        doc = self.reviewed(request_type="Erasure")
        doc = service.locate(NameIn(name=doc.name))
        member = next(r for r in doc.records if r.ref_doctype == "Party Member")
        service.set_exemption(
            ExemptionIn(name=doc.name, row=member.name, exemption="Legal claims", note="Dispute")
        )
        service.execute(ExecuteIn(name=doc.name))
        service.run_erasure(doc.name)
        doc = service.load(doc.name)
        member = next(r for r in doc.records if r.ref_doctype == "Party Member")
        self.assertEqual(member.outcome, "retained")
        self.assertTrue(frappe.db.exists("Party Member", self.member))
        # The account was renamed: the request now names the pseudonym, not the address.
        self.assertTrue(doc.user.startswith("erased-"))
        self.assertEqual(doc.requester_email, PERSON)  # kept to send the response
        self.assertCode(
            "tcf_governance.privacy.recipients_required",
            lambda: service.close(
                CloseIn(
                    name=service.send_response(
                        ResponseIn(name=doc.name, summary="Erased", channel="Letter")
                    ).name
                )
            ),
        )

    def test_sec_priv_004_a_restriction_and_its_lifting(self) -> None:
        doc = self.reviewed(request_type="Restriction")
        doc = service.execute(ExecuteIn(name=doc.name))
        self.assertTrue(doc.restriction)
        subject = DataSubject(kind="user", id=PERSON)
        self.assertTrue(privacy.is_restricted("Party Member", self.member))
        self.assertFalse(privacy.is_restricted("Data Subject Request", doc.name))
        self.assertCode(
            "core.privacy.notice_required",
            lambda: (
                service.lift_restriction(
                    LiftIn(name=doc.name, reason="Accuracy checked", told_on=None)
                )
                if not frappe.db.set_value(
                    "Data Subject Request", doc.name, "requester_email", None
                )
                else None
            ),
        )
        service.lift_restriction(
            LiftIn(name=doc.name, reason="Accuracy checked", told_on=now_datetime())
        )
        self.assertIsNone(privacy.restriction_of(subject))

    def test_sec_priv_004_rectification_is_recorded_per_record(self) -> None:
        doc = self.reviewed(request_type="Rectification", details="My role is Buyer")
        doc = service.locate(NameIn(name=doc.name))
        doc = service.restrict(NoteIn(name=doc.name, note="While we check"))
        self.assertTrue(doc.restriction)
        doc = service.execute(ExecuteIn(name=doc.name))
        row = doc.records[0]
        doc = service.mark_rectified(RowIn(name=doc.name, row=row.name))
        self.assertEqual(doc.records[0].outcome, "rectified")
        self.assertEqual(doc.records[0].rectified_by, DPO)


class TestEdgeCases(RequestCase):
    def test_sec_priv_004_nobody_handles_their_own_request(self) -> None:
        doc = service.create(request(user=OTHER_DPO, requester_name="T Officer"))
        frappe.set_user(OTHER_DPO)
        self.assertEqual(service.actions(doc), [])
        self.assertCode(
            "tcf_governance.privacy.own_request",
            lambda: service.verify_identity(IdentityIn(name=doc.name, method="Other")),
        )

    def test_sec_priv_004_a_representative_shows_their_authority(self) -> None:
        self.assertCode(
            "tcf_governance.privacy.representative_evidence",
            lambda: service.create(request(on_behalf=True, representative_name="T Lawyer")),
        )
        doc = service.create(
            request(on_behalf=True, representative_name="T Lawyer", authority_evidence="Mandate")
        )
        self.assertIsNone(doc.requester_email)  # not the person's own address

    def test_sec_priv_004_an_organisation_has_no_data_subject_rights(self) -> None:
        self.assertCode(
            "tcf_governance.privacy.not_a_person",
            lambda: service.create(request(subject_kind="party", user=None, party=self.party)),
        )

    def test_sec_priv_004_a_person_without_account_is_searched_by_hand(self) -> None:
        doc = service.create(
            request(subject_kind="none", user=None, requester_email="x@example.com")
        )
        doc = service.verify_identity(IdentityIn(name=doc.name, method="Other"))
        self.assertCode(
            "tcf_governance.privacy.no_subject", lambda: service.locate(NameIn(name=doc.name))
        )
        doc = service.execute(ExecuteIn(name=doc.name))
        self.assertEqual(doc.status, "In progress")

    def test_sec_priv_004_a_repeat_is_marked_and_may_be_rejected(self) -> None:
        first = service.create(request())
        second = service.create(request())
        self.assertEqual(second.duplicate_of, first.name)
        doc = service.reject(
            RejectIn(
                name=second.name, reason="Same request", duplicate_of=first.name, excessive=True
            )
        )
        self.assertEqual((doc.status, doc.excessive), ("Rejected", 1))

    def test_sec_priv_004_an_extension_only_in_the_first_month(self) -> None:
        late = service.create(request(received_on=now_datetime() - timedelta(days=40)))
        self.assertCode(
            "tcf_governance.privacy.extension_too_late",
            lambda: service.extend(
                ExtendIn(name=late.name, reason="Complex", told_on=now_datetime())
            ),
        )
        doc = service.create(request(request_type="Erasure"))
        doc = service.extend(ExtendIn(name=doc.name, reason="Complex", told_on=now_datetime()))
        self.assertEqual(
            getdate(doc.due_on), getdate(frappe.utils.add_months(getdate(doc.received_on), 3))
        )
        self.assertCode(
            "tcf_governance.privacy.already_extended",
            lambda: service.extend(ExtendIn(name=doc.name, reason="Again", told_on=now_datetime())),
        )

    def test_sec_priv_004_officers_are_reminded_on_day_20(self) -> None:
        doc = service.create(request(received_on=now_datetime() - timedelta(days=21)))
        frappe.set_user("Administrator")
        service.remind()
        self.assertEqual(service.load(doc.name).reminders_sent, 1)
        service.remind()
        self.assertEqual(service.load(doc.name).reminders_sent, 1)  # once per day mark

    def test_sec_priv_004_the_auditor_sees_requests_without_who_asks(self) -> None:
        doc = service.create(request(details="Everything about me"))
        frappe.set_user(AUDITOR_USER)
        out = queries.request(doc.name)
        self.assertTrue(out.masked)
        self.assertIsNone(out.requester_name)
        self.assertIsNone(out.user)
        self.assertIsNone(out.details)
        self.assertEqual(out.actions, [])
        self.assertTrue(all(e.note is None and e.by_user is None for e in out.events))


class TestMyData(RequestCase):
    def test_sec_priv_004_a_signed_in_person_asks_about_their_own_data(self) -> None:
        frappe.set_user(PERSON)
        doc = service.create_mine(MyRequestIn(request_type="Access", details="All of it"))
        self.assertEqual(doc.status, "In review")  # who asks is known
        self.assertEqual(doc.identity_method, "Signed in to the portal")
        self.assertCode(
            "tcf_governance.privacy.already_open",
            lambda: service.create_mine(MyRequestIn(request_type="Access")),
        )
        mine = queries.my_requests().items
        self.assertEqual([r.name for r in mine], [doc.name])
        service.withdraw_mine(NameIn(name=doc.name))
        self.assertEqual(service.load(doc.name).status, "Withdrawn")

    def test_sec_priv_007_nobody_reads_someone_else_s_requests(self) -> None:
        doc = service.create(request())
        stranger = "t-gov-dsr-stranger@example.com"
        make_user(stranger, website_user=True)
        frappe.set_user(stranger)
        self.assertEqual(queries.my_requests().items, [])
        self.assertFalse(frappe.has_permission("Data Subject Request", "read", doc=doc))
        self.assertCode("core.not_found", lambda: service.withdraw_mine(NameIn(name=doc.name)))

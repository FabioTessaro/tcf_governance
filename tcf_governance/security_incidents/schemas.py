"""API types of the security incidents page (BE-API-011, 012; guide 309)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from tcf_core.sdk.pagination import ListPage
from tcf_core.sdk.privacy import pii

Status = Literal["Candidate", "Open", "Contained", "Closed", "Dismissed"]
Severity = Literal["Unassessed", "Low", "Medium", "High", "Critical"]


class Milestone(BaseModel):
    """A reporting deadline (GDPR, NIS2, CRA) and when it was met."""

    model_config = ConfigDict(frozen=True)
    key: str  # the deadline's field, e.g. "early_warning_due"
    due: datetime
    done_on: datetime | None = None
    overdue: bool


class IncidentRow(BaseModel):
    model_config = ConfigDict(frozen=True)
    name: str
    title: str
    status: str
    severity: str
    detected_at: datetime | None = None
    source: str | None = None
    personal_data_involved: bool
    next_due: datetime | None = None  # the earliest deadline not yet met
    overdue: bool


class IncidentPage(ListPage[IncidentRow]):
    """One page of incidents."""


class IncidentOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    name: str
    title: str
    status: str
    severity: str
    detected_at: datetime | None = None
    source: str | None = None
    detector_key: str | None = None
    classification: str | None = None
    affected_systems: str | None = None
    affected_data: str | None = pii(default=None)
    personal_data_involved: bool
    breach_tasks_created: bool
    actively_exploited_vulnerability: bool
    description: str | None = pii(default=None)
    evidence: str | None = pii(default=None)
    resolution: str | None = pii(default=None)
    corrective_measure_on: datetime | None = None
    closed_on: datetime | None = None
    milestones: list[Milestone]
    can_edit: bool


class IncidentIn(BaseModel):
    """A new incident (NAME empty) or the new values of one; the milestones' deadlines are
    computed by core, their dates of completion are entered here."""

    model_config = ConfigDict(extra="forbid")
    name: str | None = None
    title: str = Field(min_length=1, max_length=140)
    status: Status = "Open"
    severity: Severity = "Unassessed"
    detected_at: datetime | None = None
    classification: str | None = None
    affected_systems: str | None = Field(default=None, max_length=2000)
    affected_data: str | None = Field(default=None, max_length=2000)
    personal_data_involved: bool = False
    actively_exploited_vulnerability: bool = False
    description: str | None = Field(default=None, max_length=20_000)
    resolution: str | None = Field(default=None, max_length=20_000)
    corrective_measure_on: datetime | None = None
    authority_notified_on: datetime | None = None
    early_warning_sent_on: datetime | None = None
    notification_sent_on: datetime | None = None
    final_report_sent_on: datetime | None = None
    cra_early_warning_sent_on: datetime | None = None
    cra_notification_sent_on: datetime | None = None
    cra_final_report_sent_on: datetime | None = None


class IncidentName(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)

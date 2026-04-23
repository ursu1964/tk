from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Incident(Base):
    __tablename__ = "incidents"
    __table_args__ = (
        UniqueConstraint("tenant_id", "number", name="uq_incidents_tenant_number"),
    )

    sys_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True, default="default")
    number: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    sys_created_on: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)
    sys_created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sys_updated_on: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)
    sys_updated_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    business_service: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    service_offering: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cmdb_ci: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    assignment_group: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    assigned_to: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    state: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    incident_state: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    reopen_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    impact: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    urgency: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    priority: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)

    short_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    work_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    close_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    close_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    opened_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    resolved_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)
    due_date: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)
    sla_due: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)

    business_duration: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    calendar_duration: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    parent_incident: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    problem_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    change_request: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    caused_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    related_records: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    correlation_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    correlation_display: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    u_alert_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    u_source_system: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)

    server_links: Mapped[list["IncidentServerLink"]] = relationship(
        "IncidentServerLink",
        back_populates="incident",
        cascade="all, delete-orphan",
    )
    application_links: Mapped[list["IncidentApplicationLink"]] = relationship(
        "IncidentApplicationLink",
        back_populates="incident",
        cascade="all, delete-orphan",
    )
    event_links: Mapped[list["EventIncidentLink"]] = relationship(
        "EventIncidentLink",
        back_populates="incident",
        cascade="all, delete-orphan",
    )

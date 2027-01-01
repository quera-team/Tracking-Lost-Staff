"""Lost-item report (case)."""

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Sequence,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, EntityMixin
from app.modules.identity.models import ItemCategory, Trip, User


class CaseStatus(StrEnum):
    AI_ACTIVE = "AI_ACTIVE"
    WAITING_FOR_AGENT = "WAITING_FOR_AGENT"
    IN_PROGRESS = "IN_PROGRESS"
    CLOSED = "CLOSED"


class CasePriority(StrEnum):
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"


# A sequence keeps case numbers unique under concurrent inserts. Gaps are expected.
case_number_seq = Sequence("case_number_seq", metadata=Base.metadata)


class Case(EntityMixin, Base):
    __tablename__ = "cases"
    __table_args__ = (
        # Binds a case to a trip of the same passenger. Skipped when trip_id is null.
        ForeignKeyConstraint(
            ["trip_id", "passenger_id"],
            ["trips.id", "trips.passenger_id"],
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "status IN ('AI_ACTIVE', 'WAITING_FOR_AGENT', 'IN_PROGRESS', 'CLOSED')",
            name="status_valid",
        ),
        CheckConstraint(
            "priority IN ('NORMAL', 'HIGH', 'URGENT')", name="priority_valid"
        ),
        CheckConstraint(
            "(status = 'IN_PROGRESS') = (assigned_agent_id IS NOT NULL)",
            name="agent_only_in_progress",
        ),
        CheckConstraint(
            "jsonb_typeof(item_attributes) = 'object'", name="item_attributes_object"
        ),
        CheckConstraint(
            "version > 0 AND chat_version > 0 AND summary_generation > 0",
            name="versions_positive",
        ),
        Index(
            "ix_cases_passenger_id_updated_at", "passenger_id", text("updated_at DESC")
        ),
        Index(
            "ix_cases_status_priority_created_at", "status", "priority", "created_at"
        ),
        Index("ix_cases_assigned_agent_id_status", "assigned_agent_id", "status"),
    )

    case_number: Mapped[str] = mapped_column(
        unique=True,
        server_default=text("'CASE-' || nextval('case_number_seq')"),
    )
    passenger_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    # Optional until D-001 is approved.
    trip_id: Mapped[uuid.UUID | None] = mapped_column()
    category_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("item_categories.id", ondelete="RESTRICT")
    )
    title: Mapped[str]
    description: Mapped[str]
    item_attributes: Mapped[dict[str, Any]] = mapped_column(
        JSONB, server_default=text("'{}'::jsonb")
    )
    lost_at: Mapped[datetime | None]
    lost_location: Mapped[str | None]
    priority: Mapped[str] = mapped_column(server_default=CasePriority.NORMAL.value)
    status: Mapped[str] = mapped_column(server_default=CaseStatus.AI_ACTIVE.value)
    assigned_agent_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    requested_human_at: Mapped[datetime | None]
    closed_at: Mapped[datetime | None]
    closure_reason: Mapped[str | None]
    version: Mapped[int] = mapped_column(BigInteger, server_default=text("1"))
    chat_version: Mapped[int] = mapped_column(BigInteger, server_default=text("1"))
    summary_generation: Mapped[int] = mapped_column(
        BigInteger, server_default=text("1")
    )

    passenger: Mapped[User] = relationship(foreign_keys=[passenger_id], lazy="raise")
    assigned_agent: Mapped[User | None] = relationship(
        foreign_keys=[assigned_agent_id], lazy="raise"
    )
    category: Mapped[ItemCategory] = relationship(lazy="raise")
    trip: Mapped[Trip | None] = relationship(
        primaryjoin=lambda: Case.trip_id == Trip.id,
        foreign_keys=[trip_id],
        lazy="raise",
    )

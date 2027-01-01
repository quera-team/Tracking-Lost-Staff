"""Users, vehicles, trips, and item categories."""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, EntityMixin


class UserRole(StrEnum):
    PASSENGER = "PASSENGER"
    SUPPORT_AGENT = "SUPPORT_AGENT"


class User(EntityMixin, Base):
    """Passenger or support-agent account identified by canonical email."""

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint("char_length(email) <= 254", name="email_length"),
        CheckConstraint("role IN ('PASSENGER', 'SUPPORT_AGENT')", name="role"),
        CheckConstraint(
            "char_length(password_hash) > 0", name="password_hash_nonempty"
        ),
    )

    email: Mapped[str] = mapped_column(String(254), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=UserRole.PASSENGER.value,
        server_default=text("'PASSENGER'"),
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )


class Vehicle(EntityMixin, Base):
    __tablename__ = "vehicles"

    vehicle_identifier: Mapped[str | None] = mapped_column(unique=True)
    make_model: Mapped[str | None]
    color: Mapped[str | None]


class Trip(EntityMixin, Base):
    __tablename__ = "trips"
    __table_args__ = (
        # Target of the composite foreign key on cases.
        UniqueConstraint("id", "passenger_id"),
        CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at",
            name="ended_after_started",
        ),
        Index(
            "ix_trips_passenger_id_started_at",
            "passenger_id",
            text("started_at DESC"),
        ),
    )

    passenger_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("vehicles.id", ondelete="RESTRICT")
    )
    started_at: Mapped[datetime]
    ended_at: Mapped[datetime | None]
    origin: Mapped[str | None]
    destination: Mapped[str | None]

    passenger: Mapped[User] = relationship(lazy="raise")
    vehicle: Mapped[Vehicle | None] = relationship(lazy="raise")


class ItemCategory(EntityMixin, Base):
    __tablename__ = "item_categories"

    code: Mapped[str] = mapped_column(unique=True)
    title: Mapped[str]
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))

"""Users, vehicles, trips, and item categories."""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.database import Base, EntityMixin


class UserRole(StrEnum):
    PASSENGER = "PASSENGER"
    SUPPORT_AGENT = "SUPPORT_AGENT"


def normalize_login_identifier(value: str) -> str:
    """Return the stored form of an email or username. Use it for lookups too."""
    return value.strip().lower()


class User(EntityMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('PASSENGER', 'SUPPORT_AGENT')", name="role_valid"),
        CheckConstraint(
            "email = lower(btrim(email)) AND position('@' in email) > 1",
            name="email_normalized",
        ),
        # No "@" is allowed, so a username can never equal another user's email.
        CheckConstraint(
            "username ~ '^[a-z0-9][a-z0-9_.-]{2,31}$'", name="username_format"
        ),
    )

    email: Mapped[str] = mapped_column(unique=True)
    username: Mapped[str] = mapped_column(unique=True)
    display_name: Mapped[str]
    password_hash: Mapped[str]
    role: Mapped[str]
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))

    @validates("email", "username")
    def _normalize(self, _key: str, value: str) -> str:
        return normalize_login_identifier(value)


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
            "ended_at IS NULL OR ended_at >= started_at", name="ended_after_started"
        ),
        Index(
            "ix_trips_passenger_id_started_at", "passenger_id", text("started_at DESC")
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

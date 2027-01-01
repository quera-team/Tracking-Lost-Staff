"""Queries for users, trips, and item categories.

Repositories flush but never commit: the calling service owns the transaction.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.email_normalization import (
    EmailNormalizationError,
    normalize_email,
)
from app.modules.identity.models import ItemCategory, Trip, User


class DuplicateUserError(Exception):
    """The canonical email already belongs to another user."""


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, user: User) -> User:
        """Insert a user whose password is already hashed."""
        try:
            # The savepoint keeps the caller's transaction usable after a duplicate.
            async with self._session.begin_nested():
                self._session.add(user)
        except IntegrityError as error:
            message = str(error.orig)
            if "uq_users_email" in message:
                # "from None" keeps the email in the SQL parameters out of logs.
                raise DuplicateUserError from None
            raise
        return user

    async def get(self, user_id: uuid.UUID) -> User | None:
        return await self._session.get(User, user_id)

    async def get_by_login(self, identifier: str) -> User | None:
        """Find a user by canonical normalized email (D-011).

        Malformed identifiers return ``None`` without hitting the database.
        Inactive users are returned too; the service must check ``is_active``.
        """
        try:
            canonical_email = normalize_email(identifier)
        except EmailNormalizationError:
            return None
        return await self._session.scalar(
            select(User).where(User.email == canonical_email)
        )


class TripRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_for_passenger(
        self, trip_id: uuid.UUID, passenger_id: uuid.UUID
    ) -> Trip | None:
        return await self._session.scalar(
            select(Trip).where(Trip.id == trip_id, Trip.passenger_id == passenger_id)
        )


class ItemCategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_active(self, category_id: uuid.UUID) -> ItemCategory | None:
        return await self._session.scalar(
            select(ItemCategory).where(
                ItemCategory.id == category_id, ItemCategory.is_active
            )
        )

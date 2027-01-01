"""Repository queries for user identity and refresh sessions."""

import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_session import RefreshSession
from app.models.user import User


class UserRepository:
    """Persistence queries for users."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self._session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    def add(self, user: User) -> None:
        self._session.add(user)


class RefreshSessionRepository:
    """Persistence queries for rotating refresh sessions."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def add(self, refresh_session: RefreshSession) -> None:
        self._session.add(refresh_session)

    async def get_by_token_hash(
        self,
        token_hash: str,
        *,
        for_update: bool = False,
    ) -> RefreshSession | None:
        statement = select(RefreshSession).where(
            RefreshSession.token_hash == token_hash
        )
        if for_update:
            statement = statement.with_for_update()
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def revoke_family(
        self,
        family_id: uuid.UUID,
        *,
        revoked_at: datetime,
        reason: str,
    ) -> int:
        statement = (
            update(RefreshSession)
            .where(
                RefreshSession.family_id == family_id,
                RefreshSession.revoked_at.is_(None),
            )
            .values(revoked_at=revoked_at, revocation_reason=reason)
        )
        result = await self._session.execute(statement)
        return int(getattr(result, "rowcount", 0) or 0)

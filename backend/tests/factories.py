"""Builders for synthetic test rows."""

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Case, ItemCategory, User
from app.modules.identity.models import UserRole

STARTED = datetime(2027, 1, 1, 19, 0, tzinfo=UTC)


def make_user(name: str, role: UserRole = UserRole.PASSENGER, **overrides) -> User:
    values = {
        "email": f"{name}@example.com",
        "username": name,
        "display_name": name,
        "password_hash": "not-a-real-hash",
        "role": role,
    }
    return User(**(values | overrides))


async def add(session: AsyncSession, *rows: object) -> None:
    session.add_all(rows)
    await session.flush()


def make_case(passenger: User, category: ItemCategory, **overrides) -> Case:
    values = {
        "passenger_id": passenger.id,
        "category_id": category.id,
        "title": "کیس هندزفری",
        "description": "روی صندلی عقب جا مانده",
    }
    return Case(**(values | overrides))

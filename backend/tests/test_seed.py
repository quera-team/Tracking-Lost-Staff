"""Development data tests."""

import base64
import hashlib
from datetime import time

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ItemCategory, Trip, User, Vehicle
from app.modules.identity.repository import UserRepository
from app.seed import DEMO_PASSWORD, TEHRAN, ensure_local, seed, seed_id


@pytest.mark.anyio
async def test_seed_can_run_twice(session: AsyncSession) -> None:
    await seed(session)
    session.expunge_all()
    await seed(session)

    counts = [
        await session.scalar(select(func.count()).select_from(model))
        for model in (User, Vehicle, Trip, ItemCategory)
    ]
    assert counts == [4, 3, 4, 8]


@pytest.mark.anyio
async def test_seed_resets_a_changed_account(session: AsyncSession) -> None:
    await seed(session)
    user = await session.get_one(User, seed_id("user", "operator1"))
    user.password_hash, user.is_active = "changed", False
    await session.flush()

    await seed(session)
    await session.refresh(user)
    assert user.is_active is True
    assert user.password_hash != "changed"


@pytest.mark.anyio
@pytest.mark.parametrize("name", ["passenger1", "passenger2", "operator1", "operator2"])
async def test_demo_account_has_both_logins_and_a_valid_hash(
    session: AsyncSession, name: str
) -> None:
    await seed(session)
    users = UserRepository(session)
    user = await users.get_by_login(name)

    assert user is not None
    assert await users.get_by_login(f"{name}@example.com") is user
    _, n, r, p, salt, key = user.password_hash.split("$")
    expected = hashlib.scrypt(
        DEMO_PASSWORD.encode(),
        salt=base64.b64decode(salt),
        n=int(n),
        r=int(r),
        p=int(p),
    )
    assert base64.b64decode(key) == expected


@pytest.mark.anyio
async def test_trips_match_the_brief(session: AsyncSession) -> None:
    await seed(session)
    first, second = seed_id("user", "passenger1"), seed_id("user", "passenger2")
    trips = list(await session.scalars(select(Trip).order_by(Trip.ended_at)))

    shared_car = seed_id("vehicle", "CAR-1")
    shared = [trip for trip in trips if trip.vehicle_id == shared_car]
    others = [trip for trip in trips if trip.vehicle_id != shared_car]
    assert [
        (trip.passenger_id, trip.ended_at.astimezone(TEHRAN).time())
        for trip in shared
        if trip.ended_at is not None
    ] == [(first, time(19, 24)), (second, time(19, 51))]
    assert {trip.passenger_id for trip in others} == {first, second}
    assert len({trip.vehicle_id for trip in others}) == 2


def test_seed_refuses_a_remote_database() -> None:
    ensure_local("postgresql+asyncpg://user:secret@127.0.0.1:5432/app")
    with pytest.raises(SystemExit, match=r"db\.example\.com") as error:
        ensure_local("postgresql+asyncpg://user:secret@db.example.com/app")
    assert "secret" not in str(error.value)

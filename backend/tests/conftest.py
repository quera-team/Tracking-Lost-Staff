"""PostgreSQL fixtures. Tests fail, and are never skipped, without a database."""

import asyncio
import uuid
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from factories import STARTED, add, make_user
from sqlalchemy import text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.models import ItemCategory, Trip, User, Vehicle
from app.modules.identity.models import UserRole

BACKEND_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def _run_admin(url: URL, statement: str) -> None:
    engine = create_async_engine(url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    async with engine.connect() as connection:
        await connection.execute(text(statement))
    await engine.dispose()


@contextmanager
def temporary_database() -> Iterator[URL]:
    """Create a uniquely named empty database and drop it afterwards."""
    admin_url = make_url(get_settings().database_url.get_secret_value())
    name = f"test_{uuid.uuid4().hex}"
    asyncio.run(_run_admin(admin_url, f'CREATE DATABASE "{name}"'))
    try:
        yield admin_url.set(database=name)
    finally:
        asyncio.run(_run_admin(admin_url, f'DROP DATABASE "{name}" WITH (FORCE)'))


def alembic_config(url: URL) -> Config:
    config = Config(BACKEND_ROOT / "alembic.ini")
    config.attributes["database_url"] = url.render_as_string(hide_password=False)
    return config


@pytest.fixture(scope="session")
def test_database_url() -> Iterator[URL]:
    """Database shared by this run, with its schema built by the migrations."""
    with temporary_database() as url:
        command.upgrade(alembic_config(url), "head")
        yield url


@pytest.fixture
async def session(
    test_database_url: URL, anyio_backend: str
) -> AsyncIterator[AsyncSession]:
    """Session whose work is rolled back after each test."""
    engine = create_async_engine(test_database_url, poolclass=NullPool)
    async with AsyncSession(engine, expire_on_commit=False) as db:
        yield db
    await engine.dispose()


@pytest.fixture
async def passenger(session: AsyncSession) -> User:
    user = make_user("passenger1")
    await add(session, user)
    return user


@pytest.fixture
async def agent(session: AsyncSession) -> User:
    user = make_user("operator1", UserRole.SUPPORT_AGENT)
    await add(session, user)
    return user


@pytest.fixture
async def category(session: AsyncSession) -> ItemCategory:
    row = ItemCategory(code="HEADPHONES", title="هندزفری")
    await add(session, row)
    return row


@pytest.fixture
async def trip(session: AsyncSession, passenger: User) -> Trip:
    vehicle = Vehicle(vehicle_identifier="12-345", make_model="Peugeot 206")
    await add(session, vehicle)
    row = Trip(
        passenger_id=passenger.id,
        vehicle_id=vehicle.id,
        started_at=STARTED,
        ended_at=STARTED + timedelta(minutes=24),
    )
    await add(session, row)
    return row

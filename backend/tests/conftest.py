"""Shared pytest fixtures for backend unit, API, and PostgreSQL tests."""

import asyncio
import uuid
from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

import pytest
from alembic import command
from alembic.config import Config
from fastapi import Depends
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import Settings
from app.factory import create_app
from app.models import ItemCategory, Trip, User, UserRole, Vehicle
from app.modules.auth.dependencies import require_support_agent
from app.modules.auth.schemas import UserPublic
from app.modules.auth.security import PasswordService
from tests.factories import STARTED, add, make_user
from tests.support import (
    database_url,
    insert_user,
    prepare_database,
    truncate_database,
)

BACKEND_ROOT = Path(__file__).resolve().parents[1]


@dataclass
class MutableClock:
    """Deterministic aware-UTC clock used by authentication tests."""

    current: datetime

    def __call__(self) -> datetime:
        return self.current

    def advance(self, **kwargs: float) -> datetime:
        self.current = self.current + timedelta(**kwargs)
        return self.current


@pytest.fixture(scope="session")
def postgres_url() -> Iterator[str]:
    """Disposable session database built by Alembic, dropped at session end."""
    with temporary_database() as url:
        rendered = url.render_as_string(hide_password=False)
        prepare_database(rendered)
        yield rendered


@pytest.fixture
def clean_database(postgres_url: str) -> Iterator[str]:
    truncate_database(postgres_url)
    yield postgres_url
    truncate_database(postgres_url)


@pytest.fixture
def clock() -> MutableClock:
    return MutableClock(datetime(2027, 1, 1, 12, 0, tzinfo=UTC))


@pytest.fixture
def test_settings(clean_database: str) -> Settings:
    return Settings(
        jwt_secret_key=SecretStr(
            "test-jwt-secret-key-that-is-long-enough-for-hmac-sha512-signing-0123456789"
        ),
        jwt_algorithm="HS256",
        jwt_issuer="tracking-lost-staff-test",
        jwt_audience="tracking-lost-staff-test-api",
        access_token_ttl_seconds=900,
        refresh_token_ttl_seconds=3600,
        database_url=clean_database,
        password_time_cost=1,
        password_memory_cost_kib=8192,
        password_parallelism=1,
        login_rate_limit_max_attempts=5,
        login_rate_limit_window_seconds=60,
        refresh_rate_limit_max_attempts=5,
        refresh_rate_limit_window_seconds=60,
    )


@pytest.fixture
def password_service(test_settings: Settings) -> PasswordService:
    return PasswordService(
        time_cost=test_settings.password_time_cost,
        memory_cost_kib=test_settings.password_memory_cost_kib,
        parallelism=test_settings.password_parallelism,
    )


@pytest.fixture
def app(test_settings: Settings, clock: MutableClock):
    application = create_app(test_settings, clock=clock)

    @application.get("/api/v1/test/support-only", response_model=UserPublic)
    async def support_only(
        user: Annotated[User, Depends(require_support_agent)],
    ) -> UserPublic:
        return UserPublic.model_validate(user)

    return application


@pytest.fixture
def client(app) -> Iterator[TestClient]:
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client


@pytest.fixture
def create_user(
    clean_database: str,
    password_service: PasswordService,
) -> Callable[..., str]:
    def factory(
        *,
        email: str = "agent@example.com",
        password: str = "CorrectHorse123!",
        display_name: str = "Synthetic Agent",
        role: UserRole = UserRole.SUPPORT_AGENT,
        is_active: bool = True,
    ) -> str:
        insert_user(
            clean_database,
            email=email,
            display_name=display_name,
            password_hash=password_service.hash_password(password),
            role=role.value,
            is_active=is_active,
        )
        return email

    return factory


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
    """Create a uniquely named empty database and drop it afterwards.

    Admin commands run against the server maintenance database ``postgres``,
    so a disposable or non-existent test database name never blocks setup.
    """
    server_url = make_url(database_url()).set(database="postgres")
    name = f"test_{uuid.uuid4().hex}"
    asyncio.run(_run_admin(server_url, f'CREATE DATABASE "{name}"'))
    try:
        yield server_url.set(database=name)
    finally:
        asyncio.run(_run_admin(server_url, f'DROP DATABASE "{name}" WITH (FORCE)'))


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

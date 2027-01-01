"""Shared pytest fixtures for backend unit, API, and PostgreSQL tests."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.factory import create_app
from app.models.user import User, UserRole
from app.modules.auth.dependencies import require_support_agent
from app.modules.auth.schemas import UserPublic
from app.modules.auth.security import PasswordService
from tests.support import (
    database_url,
    insert_user,
    prepare_database,
    truncate_database,
)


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
def postgres_url() -> str:
    url = database_url()
    prepare_database(url)
    return url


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

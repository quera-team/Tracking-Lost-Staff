"""Synthetic test data and PostgreSQL helpers."""

import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models.user import User

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_TEST_DATABASE_URL = (
    "postgresql+asyncpg://postgres:postgres@localhost:5432/tracking_lost_staff_test"
)


def database_url() -> str:
    """Return a PostgreSQL URL on the server used to create test databases.

    ``TEST_DATABASE_URL`` takes precedence, then ``DATABASE_URL`` (so CI and
    local ``.env`` setups work without extra configuration). Tests create and
    drop their own uniquely named temporary databases and never truncate or
    reset the configured database's schema.
    """

    return (
        os.environ.get("TEST_DATABASE_URL")
        or os.environ.get("DATABASE_URL")
        or DEFAULT_TEST_DATABASE_URL
    )


async def _reset_schema(url: str) -> None:
    engine = create_async_engine(url)
    try:
        async with engine.begin() as connection:
            await connection.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            await connection.execute(text("CREATE SCHEMA public"))
    finally:
        await engine.dispose()


def prepare_database(url: str) -> None:
    """Recreate an empty schema and apply every migration from scratch."""

    asyncio.run(_reset_schema(url))
    environment = os.environ.copy()
    environment["DATABASE_URL"] = url
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_DIR,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "Alembic upgrade failed:\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )


async def _truncate(url: str) -> None:
    engine = create_async_engine(url)
    try:
        async with engine.begin() as connection:
            await connection.execute(
                text(
                    "TRUNCATE TABLE refresh_sessions, cases, trips, users, "
                    "vehicles, item_categories RESTART IDENTITY CASCADE"
                )
            )
    finally:
        await engine.dispose()


def truncate_database(url: str) -> None:
    """Remove rows between tests without repeating migrations."""

    asyncio.run(_truncate(url))


async def _insert_user(
    url: str,
    *,
    email: str,
    display_name: str,
    password_hash: str,
    role: str = "PASSENGER",
    is_active: bool = True,
    user_id: UUID | None = None,
) -> UUID:
    engine = create_async_engine(url)
    session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )
    identifier = user_id or uuid4()
    try:
        async with session_factory() as session, session.begin():
            session.add(
                User(
                    id=identifier,
                    email=email,
                    display_name=display_name,
                    password_hash=password_hash,
                    role=role,
                    is_active=is_active,
                )
            )
    finally:
        await engine.dispose()
    return identifier


def insert_user(url: str, **kwargs: Any) -> UUID:
    """Insert a synthetic user through the ORM."""

    return asyncio.run(_insert_user(url, **kwargs))


async def _execute(
    url: str,
    statement: str,
    params: dict[str, Any] | None = None,
) -> None:
    engine = create_async_engine(url)
    try:
        async with engine.begin() as connection:
            await connection.execute(text(statement), params or {})
    finally:
        await engine.dispose()


def execute_sql(
    url: str,
    statement: str,
    params: dict[str, Any] | None = None,
) -> None:
    """Execute one write statement against the disposable database."""

    asyncio.run(_execute(url, statement, params))


async def _fetch_all(
    url: str,
    statement: str,
    params: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    engine = create_async_engine(url)
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text(statement), params or {})
            return [dict(row._mapping) for row in result]
    finally:
        await engine.dispose()


def fetch_all(
    url: str,
    statement: str,
    params: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Return all rows for a test query."""

    return asyncio.run(_fetch_all(url, statement, params))

"""Migration tests: upgrade, downgrade, and agreement with the models."""

import asyncio

import pytest
from alembic import command
from sqlalchemy import Connection, text
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from app.models import Base
from tests.conftest import alembic_config, temporary_database

# Every user-defined object as PostgreSQL itself describes it.
SCHEMA_QUERY = text("""
    SELECT 'column', table_name || '.' || column_name,
           concat_ws(' ', data_type, is_nullable, column_default)
      FROM information_schema.columns WHERE table_schema = 'public'
    UNION ALL
    SELECT 'constraint', conrelid::regclass || '.' || conname,
           pg_get_constraintdef(oid)
      FROM pg_constraint WHERE connamespace = 'public'::regnamespace
    UNION ALL
    SELECT 'index', indexname, indexdef
      FROM pg_indexes WHERE schemaname = 'public'
    UNION ALL
    SELECT 'sequence', sequencename, concat_ws(' ', data_type, start_value)
      FROM pg_sequences WHERE schemaname = 'public'
""")


def read_schema(url: URL, *, create_from_models: bool = False) -> set[tuple]:
    def snapshot(connection: Connection) -> set[tuple]:
        if create_from_models:
            Base.metadata.create_all(connection)
        rows = {tuple(row) for row in connection.execute(SCHEMA_QUERY)}
        return {row for row in rows if "alembic_version" not in row[1]}

    async def run() -> set[tuple]:
        engine = create_async_engine(url, poolclass=NullPool)
        async with engine.begin() as connection:
            result = await connection.run_sync(snapshot)
        await engine.dispose()
        return result

    return asyncio.run(run())


@pytest.fixture
def empty_database_url():
    with temporary_database() as url:
        yield url


def test_upgrade_downgrade_upgrade(empty_database_url: URL) -> None:
    config = alembic_config(empty_database_url)

    command.upgrade(config, "head")
    first = read_schema(empty_database_url)
    assert {name for kind, name, _ in first if kind == "sequence"} == {
        "case_number_seq"
    }

    command.downgrade(config, "base")
    assert read_schema(empty_database_url) == set()

    command.upgrade(config, "head")
    assert read_schema(empty_database_url) == first


def test_migrations_match_models(
    empty_database_url: URL, test_database_url: URL
) -> None:
    from_models = read_schema(empty_database_url, create_from_models=True)
    from_migrations = read_schema(test_database_url)
    assert from_migrations == from_models
    command.check(alembic_config(test_database_url))

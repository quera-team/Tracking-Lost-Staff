"""PostgreSQL constraint, concurrency, and rotation integration tests."""

import asyncio
import hashlib
import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy import insert as sa_insert
from sqlalchemy.exc import DataError, IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import Settings
from app.core.errors import AppError
from app.models.user import User, UserRole
from app.modules.auth.rate_limit import InMemoryRateLimiter
from app.modules.auth.security import PasswordService, TokenService
from app.modules.auth.service import AuthService, RefreshResult
from tests.support import execute_sql, fetch_all, insert_user


def test_users_constraints_reject_invalid_rows(
    clean_database: str,
    password_service: PasswordService,
) -> None:
    existing_hash = password_service.hash_password("CorrectHorse123!")
    insert_user(
        clean_database,
        email="canonical@example.com",
        display_name="Canonical User",
        password_hash=existing_hash,
    )

    with pytest.raises(IntegrityError):
        insert_user(
            clean_database,
            email="canonical@example.com",
            display_name="Duplicate User",
            password_hash=existing_hash,
        )

    def raw_user(
        email: str, *, role: str = "PASSENGER", password_hash: str = "hash"
    ) -> None:
        execute_sql(
            clean_database,
            "INSERT INTO users (id, email, display_name, password_hash, role) "
            "VALUES (CAST(:id AS uuid), :email, :display_name, :password_hash, :role)",
            {
                "id": str(uuid.uuid4()),
                "email": email,
                "display_name": "Raw User",
                "password_hash": password_hash,
                "role": role,
            },
        )

    with pytest.raises(IntegrityError):
        raw_user("UPPER@example.com")
    with pytest.raises(IntegrityError):
        raw_user("invalid-role@example.com", role="OPERATOR")
    with pytest.raises(IntegrityError):
        raw_user("empty-hash@example.com", password_hash="")
    with pytest.raises((DataError, IntegrityError)):
        raw_user("a" * 64 + "@" + "b" * 186 + ".com")

    rows = fetch_all(clean_database, "SELECT COUNT(*) AS count FROM users")
    assert rows[0]["count"] == 1


def test_refresh_session_constraints(
    clean_database: str,
    password_service: PasswordService,
) -> None:
    user_id = insert_user(
        clean_database,
        email="session-constraints@example.com",
        display_name="Session Constraints",
        password_hash=password_service.hash_password("CorrectHorse123!"),
    )
    now = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
    token_hash = hashlib.sha256(b"token-1").hexdigest()

    def raw_session(
        *,
        session_user_id: str = str(user_id),
        token_hash_value: str = token_hash,
        created_at: datetime = now,
        expires_at: datetime | None = None,
        revoked_at: datetime | None = None,
        revocation_reason: str | None = None,
    ) -> None:
        execute_sql(
            clean_database,
            "INSERT INTO refresh_sessions "
            "(id, user_id, token_hash, family_id, created_at, expires_at, "
            "revoked_at, revocation_reason) VALUES "
            "(CAST(:id AS uuid), CAST(:user_id AS uuid), :token_hash, "
            "CAST(:family_id AS uuid), :created_at, :expires_at, :revoked_at, "
            ":revocation_reason)",
            {
                "id": str(uuid.uuid4()),
                "user_id": session_user_id,
                "token_hash": token_hash_value,
                "family_id": str(uuid.uuid4()),
                "created_at": created_at,
                "expires_at": expires_at or now.replace(day=2),
                "revoked_at": revoked_at,
                "revocation_reason": revocation_reason,
            },
        )

    missing_user = str(uuid.uuid4())
    with pytest.raises(IntegrityError):
        raw_session(session_user_id=missing_user, token_hash_value="a" * 64)
    with pytest.raises(IntegrityError):
        raw_session(token_hash_value="too-short")
    with pytest.raises(IntegrityError):
        raw_session(expires_at=now)
    with pytest.raises(IntegrityError):
        raw_session(token_hash_value="b" * 64, revoked_at=now)
    with pytest.raises(IntegrityError):
        raw_session(
            token_hash_value="c" * 64,
            revocation_reason="ROTATED",
        )
    with pytest.raises(IntegrityError):
        raw_session(
            token_hash_value="d" * 64,
            revoked_at=now,
            revocation_reason="INVALID_REASON",
        )
    with pytest.raises(IntegrityError):
        raw_session(token_hash_value="g" * 64)
    with pytest.raises(IntegrityError):
        raw_session(token_hash_value="A" * 64)

    raw_session(token_hash_value="e" * 64)
    with pytest.raises(IntegrityError):
        raw_session(token_hash_value="e" * 64)

    rows = fetch_all(
        clean_database,
        "SELECT COUNT(*) AS count FROM refresh_sessions",
    )
    assert rows[0]["count"] == 1


def test_concurrent_duplicate_email_inserts_have_one_winner(
    clean_database: str,
    password_service: PasswordService,
) -> None:
    password_hash = password_service.hash_password("CorrectHorse123!")

    async def insert(candidate_id: uuid.UUID) -> str:
        engine = create_async_engine(clean_database)
        try:
            async with engine.begin() as connection:
                await connection.execute(
                    sa_insert(User).values(
                        id=candidate_id,
                        email="concurrent@example.com",
                        display_name="Concurrent User",
                        password_hash=password_hash,
                        role=UserRole.PASSENGER.value,
                        is_active=True,
                    )
                )
            return "success"
        except IntegrityError:
            return "conflict"
        finally:
            await engine.dispose()

    async def scenario() -> list[str]:
        barrier = asyncio.Barrier(2)

        async def synchronized_insert(candidate_id: uuid.UUID) -> str:
            await barrier.wait()
            return await insert(candidate_id)

        return list(
            await asyncio.gather(
                synchronized_insert(uuid.uuid4()),
                synchronized_insert(uuid.uuid4()),
            )
        )

    outcomes = asyncio.run(scenario())
    assert sorted(outcomes) == ["conflict", "success"]
    rows = fetch_all(
        clean_database,
        "SELECT COUNT(*) AS count FROM users WHERE email = :email",
        {"email": "concurrent@example.com"},
    )
    assert rows[0]["count"] == 1


def test_concurrent_refresh_rotation_has_one_winner_and_revokes_family(
    clean_database: str,
    test_settings: Settings,
    password_service: PasswordService,
    clock,
) -> None:
    email = "concurrent-refresh@example.com"
    password = "CorrectHorse123!"
    insert_user(
        clean_database,
        email=email,
        display_name="Concurrent Refresh",
        password_hash=password_service.hash_password(password),
        role=UserRole.PASSENGER.value,
    )

    async def scenario() -> tuple[str, str]:
        engine = create_async_engine(clean_database)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        tokens = TokenService(test_settings, clock=clock)

        def service(session) -> AuthService:
            return AuthService(
                session,
                settings=test_settings,
                passwords=password_service,
                tokens=tokens,
                rate_limiter=InMemoryRateLimiter(),
                clock=clock,
            )

        try:
            async with session_factory() as session:
                login_result = await service(session).login(
                    email=email,
                    password=password,
                    client_key="login-client",
                )
            raw_refresh_token = login_result.refresh_token
            barrier = asyncio.Barrier(2)

            async def refresh(client_key: str) -> object:
                async with session_factory() as session:
                    await barrier.wait()
                    try:
                        return await service(session).refresh(
                            raw_refresh_token=raw_refresh_token,
                            client_key=client_key,
                        )
                    except AppError as exc:
                        return exc

            outcomes = await asyncio.gather(
                refresh("client-a"),
                refresh("client-b"),
            )
            successes = [
                outcome for outcome in outcomes if isinstance(outcome, RefreshResult)
            ]
            failures = [
                outcome for outcome in outcomes if isinstance(outcome, AppError)
            ]
            assert len(successes) == 1
            assert len(failures) == 1
            assert failures[0].status_code == 401
            winner_token = successes[0].refresh_token
            assert raw_refresh_token
            return raw_refresh_token, winner_token
        finally:
            await engine.dispose()

    raw_refresh_token, winner_token = asyncio.run(scenario())
    rows = fetch_all(
        clean_database,
        "SELECT token_hash, revoked_at, revocation_reason FROM refresh_sessions",
    )
    assert len(rows) == 2
    original_hash = hashlib.sha256(raw_refresh_token.encode("utf-8")).hexdigest()
    winner_hash = hashlib.sha256(winner_token.encode("utf-8")).hexdigest()
    rows_by_hash = {row["token_hash"]: row for row in rows}
    assert set(rows_by_hash) == {original_hash, winner_hash}
    assert rows_by_hash[original_hash]["revoked_at"] is not None
    assert rows_by_hash[original_hash]["revocation_reason"] == "ROTATED"
    assert rows_by_hash[winner_hash]["revoked_at"] is not None
    assert rows_by_hash[winner_hash]["revocation_reason"] == "REUSE_DETECTED"

    async def reject_revoked() -> None:
        engine = create_async_engine(clean_database)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        tokens = TokenService(test_settings, clock=clock)
        try:
            async with session_factory() as session:
                auth_service = AuthService(
                    session,
                    settings=test_settings,
                    passwords=password_service,
                    tokens=tokens,
                    rate_limiter=InMemoryRateLimiter(),
                    clock=clock,
                )
                with pytest.raises(AppError) as exc_info:
                    await auth_service.refresh(
                        raw_refresh_token=winner_token,
                        client_key="client-c",
                    )
                assert exc_info.value.status_code == 401
        finally:
            await engine.dispose()

    asyncio.run(reject_revoked())

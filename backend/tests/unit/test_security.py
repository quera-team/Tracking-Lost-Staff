"""Password hashing, access-token, refresh-token, and rate-limit unit tests."""

import base64
import hashlib
import json
import time
import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from pydantic import SecretStr

from app.core.config import Settings
from app.modules.auth.rate_limit import InMemoryRateLimiter, rate_limit_key
from app.modules.auth.security import (
    InvalidAccessTokenError,
    PasswordService,
    TokenService,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        jwt_secret_key=SecretStr(
            "unit-test-secret-key-that-is-long-enough-for-hmac-sha512-signing-012345"
        ),
        jwt_issuer="unit-issuer",
        jwt_audience="unit-audience",
        access_token_ttl_seconds=300,
    )


@pytest.fixture
def now() -> datetime:
    return datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


def test_password_service_hashes_with_argon2id_and_verifies() -> None:
    service = PasswordService(time_cost=1, memory_cost_kib=8192, parallelism=1)
    password_hash = service.hash_password("CorrectHorse123!")

    assert password_hash != "CorrectHorse123!"
    assert password_hash.startswith("$argon2id$")
    assert service.verify_password("CorrectHorse123!", password_hash)
    assert not service.verify_password("wrong-password", password_hash)
    assert not service.verify_password("CorrectHorse123!", "not-a-hash")
    service.perform_dummy_verify("CorrectHorse123!")


def test_access_token_round_trip(settings: Settings, now: datetime) -> None:
    service = TokenService(settings, clock=lambda: now)
    user_id = uuid.uuid4()
    token, expires_in = service.create_access_token(user_id)

    assert expires_in == 300
    claims = service.decode_access_token(token)
    assert claims.user_id == user_id
    assert claims.issued_at == now
    assert claims.expires_at == now + timedelta(seconds=300)
    assert claims.jti


def test_access_token_is_rejected_after_expiry(
    settings: Settings, now: datetime
) -> None:
    seen = [now]
    service = TokenService(settings, clock=lambda: seen[0])
    token, _ = service.create_access_token(uuid.uuid4())

    seen[0] = now + timedelta(seconds=300)
    with pytest.raises(InvalidAccessTokenError):
        service.decode_access_token(token)


def test_access_token_rejects_bad_signature(settings: Settings, now: datetime) -> None:
    service = TokenService(settings, clock=lambda: now)
    token, _ = service.create_access_token(uuid.uuid4())
    other_settings = settings.model_copy(
        update={"jwt_secret_key": SecretStr("different-secret-key-at-least-32-bytes")}
    )
    other_service = TokenService(other_settings, clock=lambda: now)
    with pytest.raises(InvalidAccessTokenError):
        other_service.decode_access_token(token)


def _payload(
    settings: Settings, now: datetime, **overrides: object
) -> dict[str, object]:
    payload: dict[str, object] = {
        "sub": str(uuid.uuid4()),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "exp": int((now + timedelta(seconds=300)).timestamp()),
        "nbf": int(now.timestamp()),
        "iat": int(now.timestamp()),
        "jti": str(uuid.uuid4()),
        "type": "access",
    }
    payload.update(overrides)
    return payload


def test_access_token_rejects_wrong_issuer_and_audience(
    settings: Settings, now: datetime
) -> None:
    service = TokenService(settings, clock=lambda: now)
    secret = settings.jwt_secret_key.get_secret_value()
    for overrides in (
        {"iss": "wrong-issuer"},
        {"aud": "wrong-audience"},
    ):
        token = jwt.encode(
            _payload(settings, now, **overrides),
            secret,
            algorithm="HS256",
        )
        with pytest.raises(InvalidAccessTokenError):
            service.decode_access_token(token)


def test_access_token_rejects_wrong_algorithm(
    settings: Settings, now: datetime
) -> None:
    service = TokenService(settings, clock=lambda: now)
    secret = settings.jwt_secret_key.get_secret_value()
    token = jwt.encode(_payload(settings, now), secret, algorithm="HS512")
    with pytest.raises(InvalidAccessTokenError):
        service.decode_access_token(token)


def test_access_token_rejects_alg_none(settings: Settings, now: datetime) -> None:
    service = TokenService(settings, clock=lambda: now)
    header = {"alg": "none", "typ": "JWT"}
    payload = _payload(settings, now)
    encoded_header = base64.urlsafe_b64encode(
        json.dumps(header).encode("utf-8")
    ).rstrip(b"=")
    encoded_payload = base64.urlsafe_b64encode(
        json.dumps(payload).encode("utf-8")
    ).rstrip(b"=")
    token = f"{encoded_header.decode()}.{encoded_payload.decode()}."
    with pytest.raises(InvalidAccessTokenError):
        service.decode_access_token(token)


@pytest.mark.parametrize(
    "overrides",
    [
        {"nbf": int(datetime(2027, 1, 1, 12, 5, tzinfo=UTC).timestamp())},
        {"iat": int(datetime(2027, 1, 1, 12, 5, tzinfo=UTC).timestamp())},
        {"type": "refresh"},
        {"sub": "not-a-uuid"},
        {"jti": ""},
        {"exp": int(datetime(2027, 1, 1, 11, 55, tzinfo=UTC).timestamp())},
    ],
)
def test_access_token_rejects_invalid_claims(
    settings: Settings, now: datetime, overrides: dict[str, object]
) -> None:
    service = TokenService(settings, clock=lambda: now)
    secret = settings.jwt_secret_key.get_secret_value()
    token = jwt.encode(
        _payload(settings, now, **overrides),
        secret,
        algorithm="HS256",
    )
    with pytest.raises(InvalidAccessTokenError):
        service.decode_access_token(token)


def test_access_token_requires_all_claims(settings: Settings, now: datetime) -> None:
    service = TokenService(settings, clock=lambda: now)
    secret = settings.jwt_secret_key.get_secret_value()
    for claim in ("sub", "iss", "aud", "exp", "nbf", "iat", "jti", "type"):
        payload = _payload(settings, now)
        payload.pop(claim)
        token = jwt.encode(payload, secret, algorithm="HS256")
        with pytest.raises(InvalidAccessTokenError):
            service.decode_access_token(token)


def test_access_token_rejects_malformed_and_empty(
    settings: Settings, now: datetime
) -> None:
    service = TokenService(settings, clock=lambda: now)
    for token in ("", "not-a-jwt", "a.b.c"):
        with pytest.raises(InvalidAccessTokenError):
            service.decode_access_token(token)


def test_refresh_tokens_are_opaque_and_stored_hashed() -> None:
    first = TokenService.generate_refresh_token()
    second = TokenService.generate_refresh_token()
    assert first != second
    assert len(first) >= 43
    digest = TokenService.hash_refresh_token(first)
    assert digest != first
    assert len(digest) == 64
    assert digest == hashlib.sha256(first.encode("utf-8")).hexdigest()


def test_rate_limit_key_hashes_identifiers() -> None:
    key = rate_limit_key("login", "user@example.com")
    assert "user@example.com" not in key
    assert key.startswith("login:")
    assert len(key.split(":", 1)[1]) == 64


def test_in_memory_rate_limiter_sliding_window() -> None:
    current = [100.0]

    def monotonic() -> float:
        return current[0]

    limiter = InMemoryRateLimiter(clock=monotonic)
    import asyncio

    async def scenario() -> None:
        assert await limiter.allow("key", max_attempts=2, window_seconds=10)
        assert await limiter.allow("key", max_attempts=2, window_seconds=10)
        assert not await limiter.allow("key", max_attempts=2, window_seconds=10)
        current[0] += 9.9
        assert not await limiter.allow("key", max_attempts=2, window_seconds=10)
        current[0] += 0.2
        assert await limiter.allow("key", max_attempts=2, window_seconds=10)

    asyncio.run(scenario())


def test_rate_limiter_uses_monotonic_default() -> None:
    limiter = InMemoryRateLimiter(clock=time.monotonic)
    import asyncio

    async def scenario() -> None:
        assert await limiter.allow("key", max_attempts=1, window_seconds=10)
        assert not await limiter.allow("key", max_attempts=1, window_seconds=10)

    asyncio.run(scenario())

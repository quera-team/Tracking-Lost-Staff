"""Authentication and authorization API tests against PostgreSQL."""

import base64
import hashlib
import json
import logging
import uuid
from datetime import timedelta
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.factory import create_app
from app.models.user import UserRole
from app.modules.auth.security import TokenService
from tests.support import execute_sql, fetch_all

API_PREFIX = "/api/v1"


def register(
    client: TestClient,
    *,
    email: str = "passenger@example.com",
    password: str = "CorrectHorse123!",
    display_name: str = "Synthetic Passenger",
) -> Any:
    return client.post(
        f"{API_PREFIX}/auth/register",
        json={
            "email": email,
            "password": password,
            "display_name": display_name,
        },
    )


def login(
    client: TestClient,
    *,
    email: str = "passenger@example.com",
    password: str = "CorrectHorse123!",
) -> Any:
    return client.post(
        f"{API_PREFIX}/auth/login",
        json={"email": email, "password": password},
    )


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def assert_error_envelope(
    response: Any,
    *,
    status_code: int,
    code: str,
) -> dict[str, Any]:
    assert response.status_code == status_code
    body = response.json()
    assert set(body) == {"error"}
    error = body["error"]
    assert set(error) == {"code", "message", "request_id", "details"}
    assert error["code"] == code
    assert error["request_id"]
    assert isinstance(error["details"], dict)
    return error


def _set_refresh_cookie(client: TestClient, token: str) -> None:
    client.cookies.clear()
    client.cookies.set(
        "refresh_token",
        token,
        domain="testserver.local",
        path="/api/v1/auth",
    )


def test_passenger_registration_login_and_me(
    client: TestClient,
    clean_database: str,
    password_service: Any,
) -> None:
    password = "CorrectHorse123!"
    response = register(
        client,
        email=" User@Example.COM ",
        password=password,
        display_name="  Ada Passenger  ",
    )
    assert response.status_code == 201
    public_user = response.json()
    assert set(public_user) == {
        "id",
        "email",
        "display_name",
        "role",
        "is_active",
    }
    assert public_user["email"] == "user@example.com"
    assert public_user["display_name"] == "Ada Passenger"
    assert public_user["role"] == "PASSENGER"
    assert public_user["is_active"] is True
    uuid.UUID(public_user["id"])
    assert "password" not in response.text
    assert "argon2" not in response.text

    rows = fetch_all(
        clean_database,
        "SELECT email, password_hash, role FROM users WHERE id = :id",
        {"id": public_user["id"]},
    )
    assert len(rows) == 1
    assert rows[0]["email"] == "user@example.com"
    assert rows[0]["role"] == "PASSENGER"
    assert rows[0]["password_hash"] != password
    assert rows[0]["password_hash"].startswith("$argon2id$")
    assert password_service.verify_password(password, rows[0]["password_hash"])

    login_response = login(
        client,
        email="  USER@example.com ",
        password=password,
    )
    assert login_response.status_code == 200
    token_body = login_response.json()
    assert set(token_body) == {
        "access_token",
        "token_type",
        "expires_in",
        "user",
    }
    assert token_body["token_type"] == "bearer"
    assert token_body["expires_in"] == 900
    assert token_body["user"] == public_user
    assert token_body["access_token"]
    assert "refresh_token" not in token_body
    assert "password" not in login_response.text

    cookie_header = login_response.headers["set-cookie"]
    assert "refresh_token=" in cookie_header
    assert "HttpOnly" in cookie_header
    assert "Secure" in cookie_header
    assert "SameSite=strict" in cookie_header
    assert "Path=/api/v1/auth" in cookie_header
    assert "Max-Age=3600" in cookie_header

    refresh_token = login_response.cookies.get("refresh_token")
    assert refresh_token
    refresh_rows = fetch_all(
        clean_database,
        "SELECT user_id, token_hash, family_id, revoked_at FROM refresh_sessions",
    )
    assert len(refresh_rows) == 1
    assert str(refresh_rows[0]["user_id"]) == public_user["id"]
    assert (
        refresh_rows[0]["token_hash"]
        == hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()
    )
    assert refresh_rows[0]["token_hash"] != refresh_token
    assert refresh_rows[0]["revoked_at"] is None

    me_response = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(token_body["access_token"]),
    )
    assert me_response.status_code == 200
    assert me_response.json() == public_user
    assert "password" not in me_response.text

    missing_header = client.get(f"{API_PREFIX}/me")
    assert_error_envelope(
        missing_header,
        status_code=401,
        code="UNAUTHENTICATED",
    )
    assert missing_header.headers.get("www-authenticate") == "Bearer"


def test_idn_registration_and_login_collision(client: TestClient) -> None:
    first = register(client, email="user@münchen.de")
    assert first.status_code == 201
    assert first.json()["email"] == "user@xn--mnchen-3ya.de"

    duplicate = register(client, email=" USER@XN--MNCHEN-3YA.DE ")
    assert_error_envelope(duplicate, status_code=409, code="REGISTRATION_CONFLICT")

    login_response = login(
        client,
        email=" USER@xn--mnchen-3ya.DE ",
        password="CorrectHorse123!",
    )
    assert login_response.status_code == 200
    assert login_response.json()["user"]["email"] == "user@xn--mnchen-3ya.de"


def test_duplicate_registration_is_generic_and_keeps_one_account(
    client: TestClient,
    clean_database: str,
) -> None:
    original = register(
        client,
        email="first@example.com",
        password="FirstPassword123!",
    )
    assert original.status_code == 201
    original_id = original.json()["id"]
    original_hash = fetch_all(
        clean_database,
        "SELECT password_hash FROM users WHERE id = :id",
        {"id": original_id},
    )[0]["password_hash"]

    duplicate = register(
        client,
        email=" FIRST@Example.COM ",
        password="SecondPassword123!",
        display_name="Duplicate Attempt",
    )
    error = assert_error_envelope(
        duplicate,
        status_code=409,
        code="REGISTRATION_CONFLICT",
    )
    assert error["message"] == "Registration could not be completed."
    assert "first@example.com" not in duplicate.text
    assert "SecondPassword123!" not in duplicate.text

    rows = fetch_all(
        clean_database,
        "SELECT id, email, password_hash FROM users",
    )
    assert len(rows) == 1
    assert str(rows[0]["id"]) == original_id
    assert rows[0]["password_hash"] == original_hash


def test_registration_validation_does_not_echo_secrets(
    client: TestClient,
    clean_database: str,
) -> None:
    password_sentinel = "SentinelPassword123!"
    invalid_email = register(
        client,
        email="not-an-email",
        password=password_sentinel,
    )
    error = assert_error_envelope(
        invalid_email,
        status_code=400,
        code="VALIDATION_ERROR",
    )
    assert error["details"] == {"field": "email"}
    assert password_sentinel not in invalid_email.text

    rejected_password = "S3cr3t"
    short_password = register(
        client,
        email="short@example.com",
        password=rejected_password,
    )
    assert_error_envelope(
        short_password,
        status_code=400,
        code="VALIDATION_ERROR",
    )
    assert rejected_password not in short_password.text

    extra_role = client.post(
        f"{API_PREFIX}/auth/register",
        json={
            "email": "extra@example.com",
            "password": password_sentinel,
            "display_name": "Extra Role",
            "role": "SUPPORT_AGENT",
        },
    )
    assert_error_envelope(extra_role, status_code=400, code="VALIDATION_ERROR")
    assert password_sentinel not in extra_role.text

    blank_name = register(
        client,
        email="blank@example.com",
        display_name="   ",
    )
    assert_error_envelope(blank_name, status_code=400, code="VALIDATION_ERROR")

    rows = fetch_all(clean_database, "SELECT COUNT(*) AS count FROM users")
    assert rows[0]["count"] == 0


def test_login_failures_are_indistinguishable_generic_401(
    client: TestClient,
    create_user: Any,
) -> None:
    register(client, email="active@example.com")
    create_user(
        email="disabled@example.com",
        password="CorrectHorse123!",
        role=UserRole.PASSENGER,
        is_active=False,
    )

    attempts = [
        ("not-an-email", "CorrectHorse123!"),
        ("unknown@example.com", "CorrectHorse123!"),
        ("active@example.com", "WrongPassword123!"),
        ("active@example.com", ""),
        ("disabled@example.com", "CorrectHorse123!"),
    ]
    signatures: set[tuple[int, str, str, str]] = set()
    for email, password in attempts:
        response = login(client, email=email, password=password)
        error = assert_error_envelope(
            response,
            status_code=401,
            code="UNAUTHENTICATED",
        )
        assert error["message"] == "Invalid email or password."
        assert error["details"] == {}
        assert "set-cookie" not in response.headers
        assert email not in response.text
        if password:
            assert password not in response.text
        signatures.add(
            (
                response.status_code,
                error["code"],
                error["message"],
                str(error["details"]),
            )
        )

    assert len(signatures) == 1


def test_login_request_shape_validation_occurs_before_lookup(
    client: TestClient,
) -> None:
    # Request-shape validation is allowed to return 400, but must not return an
    # authentication success cookie or account-state details.
    response = client.post(
        f"{API_PREFIX}/auth/login",
        json={"email": ["passenger@example.com"], "password": "CorrectHorse123!"},
    )
    error = assert_error_envelope(
        response,
        status_code=400,
        code="VALIDATION_ERROR",
    )
    assert "passenger@example.com" not in response.text
    assert "set-cookie" not in response.headers
    assert error["details"]["errors"]


def test_login_rate_limit(client: TestClient) -> None:
    register(client, email="limited@example.com")
    for _ in range(5):
        response = login(
            client,
            email="limited@example.com",
            password="WrongPassword123!",
        )
        assert response.status_code == 401

    blocked = login(client, email="limited@example.com")
    error = assert_error_envelope(
        blocked,
        status_code=429,
        code="RATE_LIMITED",
    )
    assert "Too many authentication attempts" in error["message"]
    assert "limited@example.com" not in blocked.text


def test_support_agent_login_and_role_authorization(
    client: TestClient,
    create_user: Any,
) -> None:
    create_user(
        email="agent@example.com",
        password="AgentPassword123!",
        display_name="Synthetic Agent",
        role=UserRole.SUPPORT_AGENT,
    )
    agent_login = login(
        client,
        email="agent@example.com",
        password="AgentPassword123!",
    )
    assert agent_login.status_code == 200
    agent_body = agent_login.json()
    assert agent_body["user"]["role"] == "SUPPORT_AGENT"
    agent_token = agent_body["access_token"]

    allowed = client.get(
        f"{API_PREFIX}/test/support-only",
        headers=auth_headers(agent_token),
    )
    assert allowed.status_code == 200
    assert allowed.json()["role"] == "SUPPORT_AGENT"
    assert allowed.json()["email"] == "agent@example.com"

    passenger = register(client, email="passenger@example.com")
    assert passenger.status_code == 201
    passenger_login = login(client, email="passenger@example.com")
    assert passenger_login.status_code == 200
    passenger_token = passenger_login.json()["access_token"]

    denied = client.get(
        f"{API_PREFIX}/test/support-only",
        headers=auth_headers(passenger_token),
    )
    error = assert_error_envelope(
        denied,
        status_code=403,
        code="FORBIDDEN",
    )
    assert error["message"] == "You do not have permission to access this resource."

    anonymous = client.get(f"{API_PREFIX}/test/support-only")
    assert_error_envelope(
        anonymous,
        status_code=401,
        code="UNAUTHENTICATED",
    )


def test_current_role_and_active_state_are_reloaded_per_request(
    client: TestClient,
    clean_database: str,
    create_user: Any,
) -> None:
    create_user(
        email="agent@example.com",
        password="AgentPassword123!",
        role=UserRole.SUPPORT_AGENT,
    )
    agent_login = login(
        client,
        email="agent@example.com",
        password="AgentPassword123!",
    )
    agent_id = agent_login.json()["user"]["id"]
    agent_token = agent_login.json()["access_token"]

    execute_sql(
        clean_database,
        "UPDATE users SET role = 'PASSENGER' WHERE id = :id",
        {"id": agent_id},
    )
    downgraded = client.get(
        f"{API_PREFIX}/test/support-only",
        headers=auth_headers(agent_token),
    )
    assert_error_envelope(downgraded, status_code=403, code="FORBIDDEN")
    me_after_downgrade = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(agent_token),
    )
    assert me_after_downgrade.status_code == 200
    assert me_after_downgrade.json()["role"] == "PASSENGER"

    execute_sql(
        clean_database,
        "UPDATE users SET role = 'SUPPORT_AGENT' WHERE id = :id",
        {"id": agent_id},
    )
    upgraded = client.get(
        f"{API_PREFIX}/test/support-only",
        headers=auth_headers(agent_token),
    )
    assert upgraded.status_code == 200
    assert upgraded.json()["role"] == "SUPPORT_AGENT"

    execute_sql(
        clean_database,
        "UPDATE users SET is_active = false WHERE id = :id",
        {"id": agent_id},
    )
    disabled = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(agent_token),
    )
    assert_error_envelope(disabled, status_code=401, code="UNAUTHENTICATED")
    disabled_login = login(
        client,
        email="agent@example.com",
        password="AgentPassword123!",
    )
    assert_error_envelope(
        disabled_login,
        status_code=401,
        code="UNAUTHENTICATED",
    )


def test_protected_routes_reject_invalid_access_tokens(
    client: TestClient,
    clock: Any,
    test_settings: Settings,
    create_user: Any,
) -> None:
    create_user(
        email="agent@example.com",
        password="AgentPassword123!",
        role=UserRole.SUPPORT_AGENT,
    )
    login_response = login(
        client,
        email="agent@example.com",
        password="AgentPassword123!",
    )
    user_id = login_response.json()["user"]["id"]
    valid_token = login_response.json()["access_token"]

    assert (
        client.get(
            f"{API_PREFIX}/me",
            headers=auth_headers(valid_token),
        ).status_code
        == 200
    )

    for header_value in ("Bearer", "Bearer garbage", "Basic dXNlcjpwYXNz"):
        response = client.get(
            f"{API_PREFIX}/me",
            headers={"Authorization": header_value},
        )
        assert_error_envelope(response, status_code=401, code="UNAUTHENTICATED")
        assert response.headers.get("www-authenticate") == "Bearer"

    clock.advance(seconds=test_settings.access_token_ttl_seconds)
    expired = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(valid_token),
    )
    assert_error_envelope(expired, status_code=401, code="UNAUTHENTICATED")

    now = clock()
    secret = test_settings.jwt_secret_key.get_secret_value()
    base_claims: dict[str, Any] = {
        "sub": user_id,
        "iss": test_settings.jwt_issuer,
        "aud": test_settings.jwt_audience,
        "exp": int((now + timedelta(seconds=300)).timestamp()),
        "nbf": int(now.timestamp()),
        "iat": int(now.timestamp()),
        "jti": str(uuid.uuid4()),
        "type": "access",
    }

    forged_tokens: list[str] = []
    forged_tokens.append(jwt.encode(base_claims, secret, algorithm="HS512"))
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "iss": "wrong-issuer"},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "aud": "wrong-audience"},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "nbf": int((now + timedelta(seconds=60)).timestamp())},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "iat": int((now + timedelta(seconds=60)).timestamp())},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "type": "refresh"},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            {**base_claims, "sub": str(uuid.uuid4())},
            secret,
            algorithm="HS256",
        )
    )
    forged_tokens.append(
        jwt.encode(
            base_claims,
            "different-signing-secret-at-least-32-bytes",
            algorithm="HS256",
        )
    )
    header = base64.urlsafe_b64encode(
        json.dumps({"alg": "none", "typ": "JWT"}).encode("utf-8")
    ).rstrip(b"=")
    payload = base64.urlsafe_b64encode(json.dumps(base_claims).encode("utf-8")).rstrip(
        b"="
    )
    forged_tokens.append(f"{header.decode()}.{payload.decode()}.")

    for token in forged_tokens:
        response = client.get(
            f"{API_PREFIX}/me",
            headers=auth_headers(token),
        )
        error = assert_error_envelope(
            response,
            status_code=401,
            code="UNAUTHENTICATED",
        )
        assert error["message"] == "Invalid authentication credentials."

    nonexistent_user = TokenService(test_settings, clock=clock).create_access_token(
        uuid.uuid4()
    )[0]
    missing_user = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(nonexistent_user),
    )
    assert_error_envelope(missing_user, status_code=401, code="UNAUTHENTICATED")


def test_refresh_rotation_replay_revocation_and_logout(
    client: TestClient,
    clean_database: str,
) -> None:
    register(client, email="refresh@example.com")
    login_response = login(client, email="refresh@example.com")
    assert login_response.status_code == 200
    first_cookie = login_response.cookies.get("refresh_token")
    first_access = login_response.json()["access_token"]
    assert first_cookie

    refresh_response = client.post(f"{API_PREFIX}/auth/refresh")
    assert refresh_response.status_code == 200
    rotated_body = refresh_response.json()
    assert set(rotated_body) == {
        "access_token",
        "token_type",
        "expires_in",
        "user",
    }
    assert rotated_body["access_token"] != first_access
    assert "refresh_token" not in rotated_body
    second_cookie = refresh_response.cookies.get("refresh_token")
    assert second_cookie and second_cookie != first_cookie
    assert "HttpOnly" in refresh_response.headers["set-cookie"]
    assert "Secure" in refresh_response.headers["set-cookie"]
    assert "SameSite=strict" in refresh_response.headers["set-cookie"]

    me_response = client.get(
        f"{API_PREFIX}/me",
        headers=auth_headers(rotated_body["access_token"]),
    )
    assert me_response.status_code == 200

    first_hash = hashlib.sha256(first_cookie.encode("utf-8")).hexdigest()
    second_hash = hashlib.sha256(second_cookie.encode("utf-8")).hexdigest()
    rows = fetch_all(
        clean_database,
        "SELECT token_hash, family_id, revoked_at, revocation_reason "
        "FROM refresh_sessions",
    )
    assert len(rows) == 2
    rows_by_hash = {row["token_hash"]: row for row in rows}
    assert set(rows_by_hash) == {first_hash, second_hash}
    assert (
        rows_by_hash[first_hash]["family_id"] == rows_by_hash[second_hash]["family_id"]
    )
    first_row = rows_by_hash[first_hash]
    second_row = rows_by_hash[second_hash]
    assert first_row["revoked_at"] is not None
    assert first_row["revocation_reason"] == "ROTATED"
    assert second_row["revoked_at"] is None

    _set_refresh_cookie(client, first_cookie)
    replay = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(replay, status_code=401, code="UNAUTHENTICATED")
    assert "Max-Age=0" in replay.headers.get("set-cookie", "")

    rows = fetch_all(
        clean_database,
        "SELECT token_hash, revoked_at, revocation_reason FROM refresh_sessions",
    )
    rows_by_hash = {row["token_hash"]: row for row in rows}
    assert rows_by_hash[first_hash]["revocation_reason"] == "ROTATED"
    assert rows_by_hash[second_hash]["revoked_at"] is not None
    assert rows_by_hash[second_hash]["revocation_reason"] == "REUSE_DETECTED"

    _set_refresh_cookie(client, second_cookie)
    after_reuse = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(after_reuse, status_code=401, code="UNAUTHENTICATED")

    # A fresh login starts a new token family and can be explicitly logged out.
    login_response = login(client, email="refresh@example.com")
    third_cookie = login_response.cookies.get("refresh_token")
    assert third_cookie
    logout = client.post(f"{API_PREFIX}/auth/logout")
    assert logout.status_code == 204
    assert "Max-Age=0" in logout.headers.get("set-cookie", "")

    _set_refresh_cookie(client, third_cookie)
    after_logout = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(after_logout, status_code=401, code="UNAUTHENTICATED")

    # Logout is idempotent for a missing/already-revoked refresh credential.
    assert client.post(f"{API_PREFIX}/auth/logout").status_code == 204


def test_refresh_rejects_expired_disabled_and_missing_credentials(
    client: TestClient,
    clock: Any,
    clean_database: str,
    test_settings: Settings,
) -> None:
    register(client, email="expiry@example.com")
    login_response = login(client, email="expiry@example.com")
    cookie = login_response.cookies.get("refresh_token")
    assert cookie

    clock.advance(seconds=test_settings.refresh_token_ttl_seconds)
    expired = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(expired, status_code=401, code="UNAUTHENTICATED")

    login_response = login(client, email="expiry@example.com")
    disabled_cookie = login_response.cookies.get("refresh_token")
    assert disabled_cookie
    execute_sql(
        clean_database,
        "UPDATE users SET is_active = false WHERE email = :email",
        {"email": "expiry@example.com"},
    )
    _set_refresh_cookie(client, disabled_cookie)
    disabled = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(disabled, status_code=401, code="UNAUTHENTICATED")
    rows = fetch_all(
        clean_database,
        "SELECT revoked_at, revocation_reason FROM refresh_sessions "
        "WHERE token_hash = :token_hash",
        {"token_hash": hashlib.sha256(disabled_cookie.encode("utf-8")).hexdigest()},
    )
    assert rows[0]["revoked_at"] is not None

    client.cookies.clear()
    missing = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(missing, status_code=401, code="UNAUTHENTICATED")


def test_refresh_rate_limit(client: TestClient) -> None:
    register(client, email="refresh-limit@example.com")
    login_response = login(client, email="refresh-limit@example.com")
    valid_cookie = login_response.cookies.get("refresh_token")
    assert valid_cookie

    for _ in range(5):
        _set_refresh_cookie(client, "invalid-refresh-token")
        response = client.post(f"{API_PREFIX}/auth/refresh")
        assert response.status_code == 401

    _set_refresh_cookie(client, valid_cookie)
    blocked = client.post(f"{API_PREFIX}/auth/refresh")
    assert_error_envelope(blocked, status_code=429, code="RATE_LIMITED")


def test_refresh_state_survives_application_restart(
    test_settings: Settings,
    clock: Any,
) -> None:
    first_app = create_app(test_settings, clock=clock)
    with TestClient(first_app, base_url="https://testserver") as first_client:
        assert register(first_client, email="restart@example.com").status_code == 201
        login_response = login(first_client, email="restart@example.com")
        assert login_response.status_code == 200
        cookie = login_response.cookies.get("refresh_token")
        assert cookie

    second_app = create_app(test_settings, clock=clock)
    with TestClient(second_app, base_url="https://testserver") as second_client:
        _set_refresh_cookie(second_client, cookie)
        refreshed = second_client.post(f"{API_PREFIX}/auth/refresh")
        assert refreshed.status_code == 200
        assert refreshed.json()["token_type"] == "bearer"


def test_credentials_tokens_and_email_are_not_logged(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    email_sentinel = "privacy-sentinel@example.com"
    password_sentinel = "PrivacyPassword123!"
    caplog.set_level(logging.DEBUG)

    register(
        client,
        email=email_sentinel,
        password=password_sentinel,
    )
    successful_login = login(
        client,
        email=email_sentinel,
        password=password_sentinel,
    )
    assert successful_login.status_code == 200
    access_token = successful_login.json()["access_token"]
    refresh_token = successful_login.cookies.get("refresh_token")
    assert refresh_token

    failed_login = login(
        client,
        email=email_sentinel,
        password="WrongPasswordSentinel123!",
    )
    assert failed_login.status_code == 401
    client.get(f"{API_PREFIX}/me", headers=auth_headers(access_token))
    client.post(f"{API_PREFIX}/auth/refresh")

    combined_logs = "\n".join(record.getMessage() for record in caplog.records)
    for sentinel in (
        email_sentinel,
        password_sentinel,
        "WrongPasswordSentinel123!",
        access_token,
        refresh_token,
        "Bearer ",
    ):
        assert sentinel not in combined_logs

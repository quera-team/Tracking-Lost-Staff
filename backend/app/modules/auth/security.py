"""Password hashing, access JWTs, and opaque refresh token helpers."""

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from argon2.low_level import Type

from app.core.clock import Clock, utc_now
from app.core.config import Settings

_DUMMY_PASSWORD = "dummy-password-for-constant-work-only"
_ALLOWED_JWT_ALGORITHMS = frozenset({"HS256"})


class InvalidAccessTokenError(ValueError):
    """Raised when an access token cannot be trusted."""


@dataclass(frozen=True)
class AccessTokenClaims:
    """Validated access token claims."""

    user_id: uuid.UUID
    jti: str
    issued_at: datetime
    expires_at: datetime


class PasswordService:
    """Argon2id password hashing and verification."""

    def __init__(
        self,
        *,
        time_cost: int,
        memory_cost_kib: int,
        parallelism: int,
    ) -> None:
        self._hasher = PasswordHasher(
            time_cost=time_cost,
            memory_cost=memory_cost_kib,
            parallelism=parallelism,
            type=Type.ID,
        )
        self._dummy_hash = self._hasher.hash(_DUMMY_PASSWORD)

    def hash_password(self, password: str) -> str:
        """Return an Argon2id hash for the given password."""

        return self._hasher.hash(password)

    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify a password against an Argon2id hash without raising."""

        try:
            return self._hasher.verify(password_hash, password)
        except (VerifyMismatchError, InvalidHashError, VerificationError):
            return False

    def perform_dummy_verify(self, password: str) -> None:
        """Spend comparable hashing work when an account does not exist."""

        try:
            self._hasher.verify(self._dummy_hash, password)
        except (VerifyMismatchError, InvalidHashError, VerificationError):
            pass


class TokenService:
    """Access JWT signing/validation and refresh token primitives."""

    def __init__(
        self,
        settings: Settings,
        *,
        clock: Clock = utc_now,
    ) -> None:
        if settings.jwt_algorithm not in _ALLOWED_JWT_ALGORITHMS:
            raise ValueError("Unsupported JWT algorithm")
        self._secret = settings.jwt_secret_key.get_secret_value()
        self._algorithm = settings.jwt_algorithm
        self._issuer = settings.jwt_issuer
        self._audience = settings.jwt_audience
        self._access_ttl_seconds = settings.access_token_ttl_seconds
        self._clock = clock

    def create_access_token(self, user_id: uuid.UUID) -> tuple[str, int]:
        """Create a short-lived access JWT and return (token, expires_in)."""

        now = self._clock()
        expires_at = now + timedelta(seconds=self._access_ttl_seconds)
        payload = {
            "sub": str(user_id),
            "iss": self._issuer,
            "aud": self._audience,
            "exp": int(expires_at.timestamp()),
            "nbf": int(now.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid.uuid4()),
            "type": "access",
        }
        token = jwt.encode(payload, self._secret, algorithm=self._algorithm)
        return token, self._access_ttl_seconds

    def decode_access_token(self, token: str) -> AccessTokenClaims:
        """Validate an access JWT and return its trusted claims."""

        if not isinstance(token, str) or not token:
            raise InvalidAccessTokenError("Missing token")

        required_claims = ("sub", "iss", "aud", "exp", "nbf", "iat", "jti", "type")
        try:
            claims = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],
                issuer=self._issuer,
                audience=self._audience,
                options={
                    "require": list(required_claims),
                    "verify_exp": False,
                    "verify_nbf": False,
                    "verify_iat": False,
                },
            )
        except jwt.PyJWTError as exc:
            raise InvalidAccessTokenError("Invalid access token") from exc

        if claims.get("type") != "access":
            raise InvalidAccessTokenError("Invalid token type")

        subject = claims.get("sub")
        if not isinstance(subject, str):
            raise InvalidAccessTokenError("Invalid subject")
        try:
            user_id = uuid.UUID(subject)
        except (ValueError, AttributeError) as exc:
            raise InvalidAccessTokenError("Invalid subject") from exc

        jti = claims.get("jti")
        if not isinstance(jti, str) or not jti:
            raise InvalidAccessTokenError("Invalid token identifier")

        timestamps: dict[str, float] = {}
        for claim_name in ("exp", "nbf", "iat"):
            value = claims.get(claim_name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise InvalidAccessTokenError("Invalid numeric claim")
            timestamps[claim_name] = float(value)

        now_timestamp = self._clock().timestamp()
        if now_timestamp >= timestamps["exp"]:
            raise InvalidAccessTokenError("Token expired")
        if now_timestamp < timestamps["nbf"]:
            raise InvalidAccessTokenError("Token not yet valid")
        if now_timestamp < timestamps["iat"]:
            raise InvalidAccessTokenError("Token issued in the future")

        issued_at = datetime.fromtimestamp(timestamps["iat"], tz=UTC)
        expires_at = datetime.fromtimestamp(timestamps["exp"], tz=UTC)
        return AccessTokenClaims(
            user_id=user_id,
            jti=jti,
            issued_at=issued_at,
            expires_at=expires_at,
        )

    @staticmethod
    def generate_refresh_token() -> str:
        """Generate an opaque, high-entropy refresh token."""

        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_refresh_token(token: str) -> str:
        """Return the SHA-256 hex digest stored for a refresh token."""

        return hashlib.sha256(token.encode("utf-8")).hexdigest()

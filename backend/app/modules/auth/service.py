"""Authentication business rules: registration, login, refresh, and logout."""

import uuid
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock, as_utc, utc_now
from app.core.config import Settings
from app.core.errors import AppError
from app.models.refresh_session import RefreshSession
from app.models.user import User, UserRole
from app.modules.auth.email_normalization import (
    EmailNormalizationError,
    normalize_email,
)
from app.modules.auth.rate_limit import RateLimiter, rate_limit_key
from app.modules.auth.repository import RefreshSessionRepository, UserRepository
from app.modules.auth.security import (
    InvalidAccessTokenError,
    PasswordService,
    TokenService,
)


@dataclass(frozen=True)
class LoginResult:
    """Successful login output."""

    access_token: str
    expires_in: int
    refresh_token: str
    user: User


@dataclass(frozen=True)
class RefreshResult:
    """Successful refresh output with a rotated refresh token."""

    access_token: str
    expires_in: int
    refresh_token: str
    user: User


class AuthService:
    """Service layer for authentication and account management."""

    def __init__(
        self,
        session: AsyncSession,
        *,
        settings: Settings,
        passwords: PasswordService,
        tokens: TokenService,
        rate_limiter: RateLimiter,
        clock: Clock = utc_now,
    ) -> None:
        self._session = session
        self._settings = settings
        self._passwords = passwords
        self._tokens = tokens
        self._rate_limiter = rate_limiter
        self._clock = clock
        self._users = UserRepository(session)
        self._refresh_sessions = RefreshSessionRepository(session)

    @staticmethod
    def _invalid_credentials() -> AppError:
        return AppError(
            status_code=401,
            code="UNAUTHENTICATED",
            message="Invalid email or password.",
        )

    @staticmethod
    def _invalid_refresh() -> AppError:
        return AppError(
            status_code=401,
            code="UNAUTHENTICATED",
            message="Invalid or expired authentication credentials.",
        )

    async def _enforce_rate_limit(
        self,
        *,
        scope: str,
        identifier: str,
        max_attempts: int,
        window_seconds: int,
    ) -> None:
        allowed = await self._rate_limiter.allow(
            rate_limit_key(scope, identifier),
            max_attempts=max_attempts,
            window_seconds=window_seconds,
        )
        if not allowed:
            raise AppError(
                status_code=429,
                code="RATE_LIMITED",
                message="Too many authentication attempts. Please try again later.",
            )

    def _login_attempt_identifier(self, email: object) -> str:
        if isinstance(email, str):
            try:
                return normalize_email(email)
            except EmailNormalizationError:
                return email.strip(" \t\n\r").lower()
        return repr(email)

    async def _create_user(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
        role: UserRole,
    ) -> User:
        try:
            canonical_email = normalize_email(email)
        except EmailNormalizationError as exc:
            raise AppError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Invalid email address.",
                details={"field": "email"},
            ) from exc

        if not isinstance(password, str) or not 8 <= len(password) <= 128:
            raise AppError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Invalid password.",
                details={"field": "password"},
            )

        if not isinstance(display_name, str):
            raise AppError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Invalid display name.",
                details={"field": "display_name"},
            )
        clean_display_name = display_name.strip()
        if not clean_display_name or len(clean_display_name) > 255:
            raise AppError(
                status_code=400,
                code="VALIDATION_ERROR",
                message="Invalid display name.",
                details={"field": "display_name"},
            )

        user = User(
            email=canonical_email,
            display_name=clean_display_name,
            password_hash=self._passwords.hash_password(password),
            role=role.value,
            is_active=True,
        )
        try:
            async with self._session.begin():
                self._users.add(user)
                await self._session.flush()
        except IntegrityError as exc:
            constraint_name = getattr(
                getattr(exc, "orig", None), "constraint_name", None
            )
            if constraint_name == "uq_users_email" or "uq_users_email" in str(
                getattr(exc, "orig", exc)
            ):
                raise AppError(
                    status_code=409,
                    code="REGISTRATION_CONFLICT",
                    message="Registration could not be completed.",
                ) from None
            raise
        return user

    async def register(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
    ) -> User:
        """Create a passenger account with a canonical email and password hash."""

        return await self._create_user(
            email=email,
            password=password,
            display_name=display_name,
            role=UserRole.PASSENGER,
        )

    async def provision_user(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
        role: UserRole,
    ) -> User:
        """Provision an account out-of-band, including support agents."""

        return await self._create_user(
            email=email,
            password=password,
            display_name=display_name,
            role=role,
        )

    async def login(
        self,
        *,
        email: str,
        password: str,
        client_key: str,
    ) -> LoginResult:
        """Authenticate a user with generic failure semantics."""

        await self._enforce_rate_limit(
            scope="login_client",
            identifier=client_key,
            max_attempts=self._settings.login_rate_limit_max_attempts,
            window_seconds=self._settings.login_rate_limit_window_seconds,
        )
        await self._enforce_rate_limit(
            scope="login_account",
            identifier=f"{client_key}:{self._login_attempt_identifier(email)}",
            max_attempts=self._settings.login_rate_limit_max_attempts,
            window_seconds=self._settings.login_rate_limit_window_seconds,
        )

        canonical_email: str | None
        try:
            canonical_email = normalize_email(email)
        except EmailNormalizationError:
            canonical_email = None

        user: User | None = None
        if canonical_email is not None:
            async with self._session.begin():
                user = await self._users.get_by_email(canonical_email)

        candidate_password = password if isinstance(password, str) else ""
        if user is None:
            self._passwords.perform_dummy_verify(candidate_password)
            raise self._invalid_credentials()

        password_matches = self._passwords.verify_password(
            candidate_password,
            user.password_hash,
        )
        if not password_matches or not user.is_active:
            raise self._invalid_credentials()

        now = self._clock()
        refresh_token = self._tokens.generate_refresh_token()
        refresh_session = RefreshSession(
            user_id=user.id,
            token_hash=self._tokens.hash_refresh_token(refresh_token),
            family_id=uuid.uuid4(),
            created_at=now,
            expires_at=now
            + timedelta(seconds=self._settings.refresh_token_ttl_seconds),
        )
        async with self._session.begin():
            self._refresh_sessions.add(refresh_session)

        access_token, expires_in = self._tokens.create_access_token(user.id)
        return LoginResult(
            access_token=access_token,
            expires_in=expires_in,
            refresh_token=refresh_token,
            user=user,
        )

    async def refresh(
        self,
        *,
        raw_refresh_token: str | None,
        client_key: str,
    ) -> RefreshResult:
        """Rotate a valid refresh token and detect reuse of revoked tokens."""

        await self._enforce_rate_limit(
            scope="refresh_client",
            identifier=client_key,
            max_attempts=self._settings.refresh_rate_limit_max_attempts,
            window_seconds=self._settings.refresh_rate_limit_window_seconds,
        )

        if not isinstance(raw_refresh_token, str) or not raw_refresh_token:
            raise self._invalid_refresh()

        token_hash = self._tokens.hash_refresh_token(raw_refresh_token)
        now = self._clock()
        failure: AppError | None = None
        result: RefreshResult | None = None

        async with self._session.begin():
            refresh_session = await self._refresh_sessions.get_by_token_hash(
                token_hash,
                for_update=True,
            )
            if refresh_session is None:
                failure = self._invalid_refresh()
            elif refresh_session.revoked_at is not None:
                # Replaying a rotated, logged-out, or already-revoked token is
                # treated as reuse and revokes the whole token family.
                await self._refresh_sessions.revoke_family(
                    refresh_session.family_id,
                    revoked_at=now,
                    reason="REUSE_DETECTED",
                )
                failure = self._invalid_refresh()
            elif as_utc(refresh_session.expires_at) <= now:
                failure = self._invalid_refresh()
            else:
                user = await self._users.get_by_id(refresh_session.user_id)
                if user is None or not user.is_active:
                    await self._refresh_sessions.revoke_family(
                        refresh_session.family_id,
                        revoked_at=now,
                        reason="LOGOUT",
                    )
                    failure = self._invalid_refresh()
                else:
                    refresh_session.revoked_at = now
                    refresh_session.revocation_reason = "ROTATED"
                    new_raw_token = self._tokens.generate_refresh_token()
                    self._refresh_sessions.add(
                        RefreshSession(
                            user_id=user.id,
                            token_hash=self._tokens.hash_refresh_token(new_raw_token),
                            family_id=refresh_session.family_id,
                            created_at=now,
                            expires_at=now
                            + timedelta(
                                seconds=self._settings.refresh_token_ttl_seconds
                            ),
                        )
                    )
                    access_token, expires_in = self._tokens.create_access_token(user.id)
                    result = RefreshResult(
                        access_token=access_token,
                        expires_in=expires_in,
                        refresh_token=new_raw_token,
                        user=user,
                    )

        if failure is not None:
            raise failure
        if result is None:
            raise self._invalid_refresh()
        return result

    async def logout(self, *, raw_refresh_token: str | None) -> None:
        """Revoke the refresh-token family for the presented token, idempotently."""

        if not isinstance(raw_refresh_token, str) or not raw_refresh_token:
            return
        token_hash = self._tokens.hash_refresh_token(raw_refresh_token)
        now = self._clock()
        async with self._session.begin():
            refresh_session = await self._refresh_sessions.get_by_token_hash(
                token_hash,
                for_update=True,
            )
            if refresh_session is not None:
                await self._refresh_sessions.revoke_family(
                    refresh_session.family_id,
                    revoked_at=now,
                    reason="LOGOUT",
                )

    async def get_current_user(self, access_token: str) -> User:
        """Validate an access token and load the current active user from DB."""

        try:
            claims = self._tokens.decode_access_token(access_token)
        except InvalidAccessTokenError as exc:
            raise AppError(
                status_code=401,
                code="UNAUTHENTICATED",
                message="Invalid authentication credentials.",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        async with self._session.begin():
            user = await self._users.get_by_id(claims.user_id)
        if user is None or not user.is_active:
            raise AppError(
                status_code=401,
                code="UNAUTHENTICATED",
                message="Invalid authentication credentials.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user

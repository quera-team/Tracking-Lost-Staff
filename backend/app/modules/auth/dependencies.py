"""FastAPI dependencies for authentication and role authorization."""

from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models.user import User, UserRole
from app.modules.auth.service import AuthService

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped async session; services own transactions."""

    session_factory = request.app.state.session_factory
    async with session_factory() as session:
        yield session


async def get_auth_service(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AuthService:
    """Build the authentication service from application state."""

    state = request.app.state
    return AuthService(
        session,
        settings=state.settings,
        passwords=state.password_service,
        tokens=state.token_service,
        rate_limiter=state.rate_limiter,
        clock=state.clock,
    )


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    """Resolve the authenticated active user from a bearer access token."""

    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise AppError(
            status_code=401,
            code="UNAUTHENTICATED",
            message="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return await service.get_current_user(credentials.credentials)


def require_roles(*allowed_roles: UserRole) -> Callable[..., Awaitable[User]]:
    """Return a dependency that enforces current database role membership."""

    allowed_values = {role.value for role in allowed_roles}

    async def dependency(
        user: Annotated[User, Depends(get_current_user)],
    ) -> User:
        if user.role not in allowed_values:
            raise AppError(
                status_code=403,
                code="FORBIDDEN",
                message="You do not have permission to access this resource.",
            )
        return user

    return dependency


require_support_agent = require_roles(UserRole.SUPPORT_AGENT)

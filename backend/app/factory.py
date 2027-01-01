"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response

from app.core.clock import Clock, utc_now
from app.core.config import Settings, get_settings
from app.core.database import create_engine, create_session_factory
from app.core.errors import register_exception_handlers
from app.modules.auth.rate_limit import InMemoryRateLimiter, RateLimiter
from app.modules.auth.router import router as auth_router
from app.modules.auth.security import PasswordService, TokenService
from app.modules.cases.router import router as case_router


def create_app(
    settings: Settings | None = None,
    *,
    clock: Clock = utc_now,
    rate_limiter: RateLimiter | None = None,
) -> FastAPI:
    """Create and configure the FastAPI application."""

    resolved_settings = settings or get_settings()
    resolved_rate_limiter = rate_limiter or InMemoryRateLimiter()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(resolved_settings.database_url)
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)
        app.state.settings = resolved_settings
        app.state.clock = clock
        app.state.password_service = PasswordService(
            time_cost=resolved_settings.password_time_cost,
            memory_cost_kib=resolved_settings.password_memory_cost_kib,
            parallelism=resolved_settings.password_parallelism,
        )
        app.state.token_service = TokenService(resolved_settings, clock=clock)
        app.state.rate_limiter = resolved_rate_limiter
        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(
        title=resolved_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.clock = clock
    app.state.rate_limiter = resolved_rate_limiter

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        header_value = request.headers.get("X-Request-ID")
        request_id = (
            header_value if header_value and len(header_value) <= 128 else str(uuid4())
        )
        request.state.request_id = request_id
        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    register_exception_handlers(app)
    app.include_router(auth_router, prefix=resolved_settings.api_v1_prefix)
    app.include_router(case_router, prefix=resolved_settings.api_v1_prefix)
    return app

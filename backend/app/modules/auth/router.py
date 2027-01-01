"""HTTP routes for authentication and account management."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from app.core.config import Settings
from app.core.errors import AppError
from app.models.user import User
from app.modules.auth.dependencies import get_auth_service, get_current_user
from app.modules.auth.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
)
from app.modules.auth.service import AuthService, LoginResult, RefreshResult

router = APIRouter()


def _set_refresh_cookie(
    response: Response,
    settings: Settings,
    refresh_token: str,
) -> None:
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=refresh_token,
        max_age=settings.refresh_token_ttl_seconds,
        path=settings.refresh_cookie_path,
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )


def _clear_refresh_cookie_header(settings: Settings) -> str:
    response = Response()
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path=settings.refresh_cookie_path,
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )
    return str(response.headers["set-cookie"])


def _client_key(request: Request) -> str:
    if request.client is None:
        return "unknown"
    return request.client.host


def _token_response(result: LoginResult | RefreshResult) -> TokenResponse:
    return TokenResponse(
        access_token=result.access_token,
        token_type="bearer",
        expires_in=result.expires_in,
        user=UserPublic.model_validate(result.user),
    )


@router.post(
    "/auth/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserPublic:
    user = await service.register(
        email=payload.email,
        password=payload.password,
        display_name=payload.display_name,
    )
    return UserPublic.model_validate(user)


@router.post("/auth/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    result = await service.login(
        email=payload.email,
        password=payload.password,
        client_key=_client_key(request),
    )
    settings: Settings = request.app.state.settings
    _set_refresh_cookie(response, settings, result.refresh_token)
    return _token_response(result)


@router.post("/auth/refresh", response_model=TokenResponse)
async def refresh(
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    settings: Settings = request.app.state.settings
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    try:
        result = await service.refresh(
            raw_refresh_token=raw_token,
            client_key=_client_key(request),
        )
    except AppError as exc:
        if exc.status_code == 401:
            exc.headers["set-cookie"] = _clear_refresh_cookie_header(settings)
        raise
    _set_refresh_cookie(response, settings, result.refresh_token)
    return _token_response(result)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Response:
    settings: Settings = request.app.state.settings
    await service.logout(
        raw_refresh_token=request.cookies.get(settings.refresh_cookie_name)
    )
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path=settings.refresh_cookie_path,
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )
    return response


@router.get("/me", response_model=UserPublic)
async def me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserPublic:
    return UserPublic.model_validate(current_user)

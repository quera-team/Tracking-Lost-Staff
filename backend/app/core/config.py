"""Environment-backed application settings.

Secrets are supplied through environment variables or an untracked local
``.env`` file. Production deployments must provide ``JWT_SECRET_KEY``.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Runtime configuration for the backend."""

    model_config = SettingsConfigDict(
        env_file=(REPOSITORY_ROOT / ".env", BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    app_name: str = "Tracking Lost Staff"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/tracking_lost_staff"
    )

    jwt_secret_key: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    jwt_issuer: str = "tracking-lost-staff"
    jwt_audience: str = "tracking-lost-staff-api"
    access_token_ttl_seconds: int = Field(default=900, gt=0, le=3600)

    refresh_token_ttl_seconds: int = Field(default=60 * 60 * 24 * 7, gt=0)
    refresh_cookie_name: str = "refresh_token"
    refresh_cookie_secure: bool = True
    refresh_cookie_samesite: Literal["lax", "strict", "none"] = "strict"
    refresh_cookie_path: str = "/api/v1/auth"

    password_time_cost: int = Field(default=3, ge=1, le=20)
    password_memory_cost_kib: int = Field(default=65536, ge=8)
    password_parallelism: int = Field(default=4, ge=1, le=16)

    login_rate_limit_max_attempts: int = Field(default=5, ge=1)
    login_rate_limit_window_seconds: int = Field(default=900, gt=0)
    refresh_rate_limit_max_attempts: int = Field(default=30, ge=1)
    refresh_rate_limit_window_seconds: int = Field(default=900, gt=0)

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret_key(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long")
        return value


@lru_cache
def get_settings() -> Settings:
    """Load settings from the process environment."""
    return Settings()  # type: ignore[call-arg]

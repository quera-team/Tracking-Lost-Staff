"""Operational CLI for out-of-band account provisioning.

Support-agent accounts are not self-registered through the public API. This
command creates a passenger or support-agent account with an Argon2id
password hash and never prints the password or password hash.
"""

import argparse
import asyncio
import getpass
import sys
from collections.abc import Sequence
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.database import create_engine, create_session_factory
from app.core.errors import AppError
from app.models.user import UserRole
from app.modules.auth.rate_limit import InMemoryRateLimiter
from app.modules.auth.security import PasswordService, TokenService
from app.modules.auth.service import AuthService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="Tracking Lost Staff operational commands.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    create_user = subcommands.add_parser(
        "create-user",
        help="Provision a passenger or support-agent account.",
    )
    create_user.add_argument("--email", required=True)
    create_user.add_argument("--display-name", required=True)
    create_user.add_argument(
        "--role",
        required=True,
        choices=[role.value for role in UserRole],
    )
    create_user.add_argument(
        "--password-stdin",
        action="store_true",
        help="Read the password from one stdin line instead of prompting.",
    )
    return parser


def _read_password(use_stdin: bool) -> str:
    if use_stdin:
        return sys.stdin.readline().rstrip("\r\n")
    first = getpass.getpass("Password: ")
    second = getpass.getpass("Confirm password: ")
    if first != second:
        raise AppError(
            status_code=400,
            code="VALIDATION_ERROR",
            message="Passwords do not match.",
        )
    return first


def _build_service(settings: Settings, session: AsyncSession) -> AuthService:
    passwords = PasswordService(
        time_cost=settings.password_time_cost,
        memory_cost_kib=settings.password_memory_cost_kib,
        parallelism=settings.password_parallelism,
    )
    return AuthService(
        session,
        settings=settings,
        passwords=passwords,
        tokens=TokenService(settings),
        rate_limiter=InMemoryRateLimiter(),
    )


async def _create_user(
    settings: Settings,
    *,
    email: str,
    password: str,
    display_name: str,
    role: UserRole,
) -> UUID:
    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    try:
        async with session_factory() as session:
            service = _build_service(settings, session)
            user = await service.provision_user(
                email=email,
                password=password,
                display_name=display_name,
                role=role,
            )
            return user.id
    finally:
        await engine.dispose()


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = get_settings()

    if args.command != "create-user":
        parser.error("Unknown command")

    try:
        password = _read_password(args.password_stdin)
        user_id = asyncio.run(
            _create_user(
                settings,
                email=args.email,
                password=password,
                display_name=args.display_name,
                role=UserRole(args.role),
            )
        )
    except AppError as exc:
        print(f"Error: {exc.message}", file=sys.stderr)
        return 2

    print(f"Created user {user_id} with role {args.role}.", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

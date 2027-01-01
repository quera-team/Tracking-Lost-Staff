"""Create synthetic development data: ``uv run python -m app.seed``.

Safe to run again: rows have fixed ids, so they are updated, not duplicated.
"""

import asyncio
import base64
import hashlib
import os
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_engine, get_session_factory
from app.models import ItemCategory, Trip, User, Vehicle
from app.modules.identity.models import UserRole

# Publicly known, so these accounts must exist only in local databases.
DEMO_PASSWORD = "demo-password"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}

TEHRAN = timezone(timedelta(hours=3, minutes=30))
_ID_NAMESPACE = uuid.UUID("5f0c1c52-9d0e-4b43-8f0c-3d4b1f6f7a10")

USERS = [
    ("passenger1", "مسافر اول", UserRole.PASSENGER),
    ("passenger2", "مسافر دوم", UserRole.PASSENGER),
    ("operator1", "سارا", UserRole.SUPPORT_AGENT),
    ("operator2", "امیر", UserRole.SUPPORT_AGENT),
]
VEHICLES = [
    ("CAR-1", "پژو ۲۰۶", "سفید"),
    ("CAR-2", "سمند", "نقره‌ای"),
    ("CAR-3", "تیبا", "مشکی"),
]
# The first two trips share a car: the brief's "one item, two passengers" scenario.
TRIPS = [
    ("passenger1", "CAR-1", (19, 2), (19, 24), "میدان ونک", "میدان آزادی"),
    ("passenger2", "CAR-1", (19, 30), (19, 51), "میدان آزادی", "میدان انقلاب"),
    ("passenger1", "CAR-2", (9, 10), (9, 42), "تجریش", "میدان ونک"),
    ("passenger2", "CAR-3", (13, 5), (13, 31), "میدان انقلاب", "سعادت‌آباد"),
]
CATEGORIES = [
    ("HEADPHONES", "هندزفری و هدفون"),
    ("PHONE", "موبایل"),
    ("BAG", "کیف"),
    ("WALLET", "کیف پول"),
    ("KEYS", "کلید"),
    ("DOCUMENTS", "مدارک"),
    ("CLOTHING", "پوشاک"),
    ("OTHER", "سایر"),
]


def seed_id(kind: str, key: str) -> uuid.UUID:
    return uuid.uuid5(_ID_NAMESPACE, f"{kind}:{key}")


def hash_password(password: str) -> str:
    """Hash with scrypt as ``scrypt$n$r$p$salt$key`` (base64 salt and key).

    Issue #31 owns the application's password hashing. Once it exists, call it
    here and run the seed again so that these accounts can log in.
    """
    n, r, p = 2**14, 8, 1
    salt = os.urandom(16)
    key = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p)
    encoded = (base64.b64encode(value).decode() for value in (salt, key))
    return "$".join(["scrypt", str(n), str(r), str(p), *encoded])


def ensure_local(database_url: str) -> None:
    host = make_url(database_url).host
    if host not in LOCAL_HOSTS:
        raise SystemExit(f"Refusing to seed demo accounts on non-local host: {host}")


def _at(clock: tuple[int, int]) -> datetime:
    return datetime(2026, 12, 31, *clock, tzinfo=TEHRAN)


async def seed(session: AsyncSession) -> None:
    """Insert or reset the demo rows. The caller commits."""
    password_hash = hash_password(DEMO_PASSWORD)
    rows: list[User | Vehicle | Trip | ItemCategory] = []
    for username, display_name, role in USERS:
        rows.append(
            User(
                id=seed_id("user", username),
                email=f"{username}@example.com",
                username=username,
                display_name=display_name,
                password_hash=password_hash,
                role=role,
                is_active=True,
            )
        )
    for identifier, make_model, color in VEHICLES:
        rows.append(
            Vehicle(
                id=seed_id("vehicle", identifier),
                vehicle_identifier=identifier,
                make_model=make_model,
                color=color,
            )
        )
    for username, car, started, ended, origin, destination in TRIPS:
        rows.append(
            Trip(
                id=seed_id("trip", f"{username}:{car}"),
                passenger_id=seed_id("user", username),
                vehicle_id=seed_id("vehicle", car),
                started_at=_at(started),
                ended_at=_at(ended),
                origin=origin,
                destination=destination,
            )
        )
    for code, title in CATEGORIES:
        rows.append(
            ItemCategory(
                id=seed_id("category", code), code=code, title=title, is_active=True
            )
        )
    for row in rows:
        await session.merge(row)
    await session.flush()


async def main() -> None:
    ensure_local(get_settings().database_url.get_secret_value())
    try:
        async with get_session_factory().begin() as session:
            await seed(session)
    finally:
        await get_engine().dispose()
    # ASCII only: some Windows consoles cannot print Persian text.
    print(f"Demo data is ready. Password for every account: {DEMO_PASSWORD}")
    for username, _, role in USERS:
        print(f"  {role:<14} {username}  {username}@example.com")


if __name__ == "__main__":
    asyncio.run(main())

"""Constraint tests: each rule must hold in PostgreSQL itself."""

from datetime import timedelta

import pytest
from factories import STARTED, add, make_case, make_user
from sqlalchemy import delete, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Case, ItemCategory, Trip, User, Vehicle
from app.modules.cases.models import CaseStatus

pytestmark = pytest.mark.anyio


async def assert_rejected(
    session: AsyncSession, constraint: str, *rows: object
) -> None:
    with pytest.raises(IntegrityError) as error:
        await add(session, *rows)
    assert constraint in str(error.value.orig)


async def test_user_defaults_and_normalization(session: AsyncSession) -> None:
    user = make_user("sara", email="  Sara@Example.COM ", username=" Sara ")
    await add(session, user)

    assert (user.email, user.username) == ("sara@example.com", "sara")
    assert user.id is not None
    assert user.is_active is True
    assert user.created_at.utcoffset() == timedelta(0)


async def test_email_is_unique_ignoring_case(
    session: AsyncSession, passenger: User
) -> None:
    other = make_user("other", email="PASSENGER1@example.com")
    await assert_rejected(session, "uq_users_email", other)


async def test_username_is_unique_ignoring_case(
    session: AsyncSession, passenger: User
) -> None:
    other = make_user("other", username="PASSENGER1")
    await assert_rejected(session, "uq_users_username", other)


@pytest.mark.parametrize("username", ["a@b.com", "ab", "with space", "", "x" * 33])
async def test_invalid_username_is_rejected(
    session: AsyncSession, username: str
) -> None:
    user = make_user("valid", username=username)
    await assert_rejected(session, "ck_users_username_format", user)


async def test_raw_sql_cannot_store_unnormalized_email(
    session: AsyncSession, passenger: User
) -> None:
    with pytest.raises(IntegrityError, match="ck_users_email_normalized"):
        await session.execute(text("UPDATE users SET email = 'Upper@example.com'"))


async def test_unknown_role_is_rejected(session: AsyncSession) -> None:
    user = make_user("boss", role="ADMIN")
    await assert_rejected(session, "ck_users_role_valid", user)


async def test_trip_cannot_end_before_it_starts(
    session: AsyncSession, passenger: User
) -> None:
    row = Trip(
        passenger_id=passenger.id,
        started_at=STARTED,
        ended_at=STARTED - timedelta(seconds=1),
    )
    await assert_rejected(session, "ck_trips_ended_after_started", row)


async def test_vehicle_identifier_is_unique_only_when_present(
    session: AsyncSession,
) -> None:
    await add(session, Vehicle(), Vehicle(), Vehicle(vehicle_identifier="A"))
    await assert_rejected(
        session, "uq_vehicles_vehicle_identifier", Vehicle(vehicle_identifier="A")
    )


async def test_case_defaults_and_relationships(
    session: AsyncSession, passenger: User, trip: Trip, category: ItemCategory
) -> None:
    first = make_case(passenger, category, trip_id=trip.id)
    second = make_case(passenger, category)
    await add(session, first, second)

    assert first.case_number.startswith("CASE-")
    assert first.case_number != second.case_number
    assert (first.status, first.priority) == ("AI_ACTIVE", "NORMAL")
    assert (first.version, first.item_attributes) == (1, {})

    first.title = "کیس مشکی"
    await session.flush()
    assert first.updated_at is not None

    session.expunge_all()
    loaded = await session.scalar(
        select(Case)
        .where(Case.id == first.id)
        .options(
            selectinload(Case.passenger),
            selectinload(Case.category),
            selectinload(Case.trip).selectinload(Trip.vehicle),
        )
    )
    assert loaded is not None
    assert loaded.title == "کیس مشکی"
    assert loaded.passenger.username == "passenger1"
    assert loaded.category.code == "HEADPHONES"
    assert loaded.trip is not None and loaded.trip.vehicle is not None


async def test_case_cannot_use_another_passengers_trip(
    session: AsyncSession, trip: Trip, category: ItemCategory
) -> None:
    other = make_user("passenger2")
    await add(session, other)
    case = make_case(other, category, trip_id=trip.id)
    await assert_rejected(session, "fk_cases_trip_id_passenger_id_trips", case)


@pytest.mark.parametrize(
    ("status", "has_agent", "allowed"),
    [
        (CaseStatus.IN_PROGRESS, True, True),
        (CaseStatus.IN_PROGRESS, False, False),
        (CaseStatus.WAITING_FOR_AGENT, False, True),
        (CaseStatus.WAITING_FOR_AGENT, True, False),
        (CaseStatus.CLOSED, True, False),
    ],
)
async def test_agent_is_set_exactly_while_in_progress(
    session: AsyncSession,
    passenger: User,
    agent: User,
    category: ItemCategory,
    status: CaseStatus,
    has_agent: bool,
    allowed: bool,
) -> None:
    case = make_case(
        passenger,
        category,
        status=status,
        assigned_agent_id=agent.id if has_agent else None,
    )
    if allowed:
        await add(session, case)
    else:
        await assert_rejected(session, "ck_cases_agent_only_in_progress", case)


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"status": "REOPENED"}, "ck_cases_status_valid"),
        ({"priority": "LOW"}, "ck_cases_priority_valid"),
        ({"item_attributes": ["black"]}, "ck_cases_item_attributes_object"),
    ],
)
async def test_invalid_case_values_are_rejected(
    session: AsyncSession,
    passenger: User,
    category: ItemCategory,
    values: dict,
    constraint: str,
) -> None:
    await assert_rejected(session, constraint, make_case(passenger, category, **values))


@pytest.mark.parametrize("model", [User, ItemCategory, Trip])
async def test_rows_used_by_a_case_cannot_be_deleted(
    session: AsyncSession,
    passenger: User,
    trip: Trip,
    category: ItemCategory,
    model: type,
) -> None:
    await add(session, make_case(passenger, category, trip_id=trip.id))
    with pytest.raises(IntegrityError):
        await session.execute(delete(model))

"""Repository tests: login lookup, access scoping, paging, and transactions."""

import asyncio
import uuid
from datetime import timedelta

import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.engine import URL
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.models import Case, ItemCategory, Trip, User
from app.modules.cases.models import CasePriority, CaseStatus
from app.modules.cases.repository import CaseRepository
from app.modules.identity.models import UserRole
from app.modules.identity.repository import (
    DuplicateUserError,
    ItemCategoryRepository,
    TripRepository,
    UserRepository,
)
from tests.factories import STARTED, add, make_case, make_user

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize(
    "identifier",
    ["passenger1@example.com", " PASSENGER1@Example.COM ", "Passenger1@Example.com"],
)
async def test_user_is_found_by_normalized_email(
    session: AsyncSession, passenger: User, agent: User, identifier: str
) -> None:
    found = await UserRepository(session).get_by_login(identifier)
    assert found is passenger


@pytest.mark.parametrize(
    "identifier", ["nobody", "", "passenger1", "passenger1@example.com\x00"]
)
async def test_unknown_login_returns_none(
    session: AsyncSession, passenger: User, identifier: str
) -> None:
    assert await UserRepository(session).get_by_login(identifier) is None


@pytest.mark.parametrize("overrides", [{"email": "PASSENGER1@example.com"}])
async def test_duplicate_user_leaves_the_transaction_usable(
    session: AsyncSession, passenger: User, overrides: dict
) -> None:
    users = UserRepository(session)
    with pytest.raises(DuplicateUserError):
        await users.add(make_user("other", **overrides))

    added = await users.add(make_user("other"))
    assert await users.get(added.id) is added


async def test_other_user_errors_are_not_reported_as_duplicates(
    session: AsyncSession,
) -> None:
    with pytest.raises(IntegrityError, match="ck_users_role"):
        await UserRepository(session).add(make_user("boss", role="ADMIN"))


async def test_trip_is_visible_only_to_its_passenger(
    session: AsyncSession, passenger: User, trip: Trip
) -> None:
    other = make_user("passenger2")
    await add(session, other)
    trips = TripRepository(session)

    assert await trips.get_for_passenger(trip.id, passenger.id) is trip
    assert await trips.get_for_passenger(trip.id, other.id) is None


async def test_inactive_category_cannot_be_selected(session: AsyncSession) -> None:
    active = ItemCategory(code="PHONE", title="موبایل")
    retired = ItemCategory(code="PAGER", title="پیجر", is_active=False)
    await add(session, active, retired)
    categories = ItemCategoryRepository(session)

    assert await categories.get_active(active.id) is active
    assert await categories.get_active(retired.id) is None


async def test_added_case_is_complete(
    session: AsyncSession, passenger: User, category: ItemCategory
) -> None:
    session.expunge(category)
    case = await CaseRepository(session).add(make_case(passenger, category))

    assert case.case_number.startswith("CASE-")
    assert case.category.code == "HEADPHONES"


async def test_passenger_sees_only_own_cases(
    session: AsyncSession, passenger: User, category: ItemCategory
) -> None:
    other = make_user("passenger2")
    await add(session, other)
    cases = CaseRepository(session)
    own = await cases.add(make_case(passenger, category))
    foreign = await cases.add(make_case(other, category))
    session.expunge_all()

    loaded = await cases.get_for_passenger(own.id, passenger.id)
    assert loaded is not None and loaded.category.code == "HEADPHONES"
    assert await cases.get_for_passenger(foreign.id, passenger.id) is None
    assert await cases.get_for_passenger(uuid.uuid4(), passenger.id) is None
    page = await cases.list_for_passenger(passenger.id, limit=10)
    assert [case.id for case in page.items] == [own.id]


async def test_agent_sees_the_queue_and_own_cases_only(
    session: AsyncSession, passenger: User, agent: User, category: ItemCategory
) -> None:
    colleague = make_user("operator2", UserRole.SUPPORT_AGENT)
    await add(session, colleague)
    in_progress = {"status": CaseStatus.IN_PROGRESS}
    waiting = make_case(passenger, category, status=CaseStatus.WAITING_FOR_AGENT)
    mine = make_case(passenger, category, assigned_agent_id=agent.id, **in_progress)
    hidden = [
        make_case(passenger, category, assigned_agent_id=colleague.id, **in_progress),
        make_case(passenger, category, status=CaseStatus.AI_ACTIVE),
        make_case(passenger, category, status=CaseStatus.CLOSED),
    ]
    await add(session, waiting, mine, *hidden)
    cases = CaseRepository(session)

    page = await cases.list_for_agent(agent.id, limit=10)
    assert {case.id for case in page.items} == {waiting.id, mine.id}
    assert await cases.get_for_agent(waiting.id, agent.id) is waiting
    assert await cases.get_for_agent(mine.id, agent.id) is mine
    for case in hidden:
        assert await cases.get_for_agent(case.id, agent.id) is None


async def test_agent_list_filters(
    session: AsyncSession, passenger: User, agent: User, category: ItemCategory
) -> None:
    waiting = {"status": CaseStatus.WAITING_FOR_AGENT}
    normal = make_case(passenger, category, **waiting)
    urgent = make_case(passenger, category, priority=CasePriority.URGENT, **waiting)
    mine = make_case(
        passenger, category, status=CaseStatus.IN_PROGRESS, assigned_agent_id=agent.id
    )
    await add(session, normal, urgent, mine)
    cases = CaseRepository(session)

    by_priority = await cases.list_for_agent(
        agent.id, limit=10, priority=CasePriority.URGENT
    )
    by_status = await cases.list_for_agent(
        agent.id, limit=10, status=CaseStatus.IN_PROGRESS
    )
    hidden_status = await cases.list_for_agent(
        agent.id, limit=10, status=CaseStatus.AI_ACTIVE
    )
    assert by_priority.items == [urgent]
    assert by_status.items == [mine]
    assert hidden_status.items == []


@pytest.mark.parametrize("viewer", ["passenger", "agent"])
async def test_paging_returns_every_case_once_in_order(
    session: AsyncSession,
    passenger: User,
    agent: User,
    category: ItemCategory,
    viewer: str,
) -> None:
    # Cases 1 and 2 share a timestamp, so the id must break the tie.
    rows = [
        make_case(
            passenger,
            category,
            status=CaseStatus.WAITING_FOR_AGENT,
            created_at=STARTED + timedelta(minutes=minute),
            updated_at=STARTED + timedelta(minutes=minute),
        )
        for minute in (0, 1, 1, 2)
    ]
    await add(session, *rows)
    cases = CaseRepository(session)
    expected = sorted(
        rows, key=lambda case: (case.created_at, case.id), reverse=viewer == "passenger"
    )

    seen: list[Case] = []
    sizes = []
    cursor = None
    while True:
        if viewer == "passenger":
            page = await cases.list_for_passenger(passenger.id, limit=2, after=cursor)
        else:
            page = await cases.list_for_agent(agent.id, limit=2, after=cursor)
        seen += page.items
        sizes.append(len(page.items))
        cursor = page.next_cursor
        if cursor is None:
            break

    assert seen == expected
    assert sizes == [2, 2]


async def test_rolled_back_work_is_not_saved(test_database_url: URL) -> None:
    engine = create_async_engine(test_database_url, poolclass=NullPool)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    with pytest.raises(IntegrityError):
        async with sessions.begin() as db:
            user = await UserRepository(db).add(make_user("rollback1"))
            await CaseRepository(db).add(make_case(user, ItemCategory(id=uuid.uuid4())))
    async with sessions() as db:
        assert await UserRepository(db).get_by_login("rollback1") is None
    await engine.dispose()


async def test_concurrent_registration_creates_one_user(
    test_database_url: URL,
) -> None:
    engine = create_async_engine(test_database_url, poolclass=NullPool)
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def register(index: int) -> None:
        async with sessions.begin() as db:
            user = make_user(f"racer{index}", email="race@example.com")
            await UserRepository(db).add(user)

    try:
        results = await asyncio.gather(
            *(register(index) for index in range(5)), return_exceptions=True
        )
        assert results.count(None) == 1
        assert sum(isinstance(r, DuplicateUserError) for r in results) == 4
        async with sessions() as db:
            same_email = User.email == "race@example.com"
            assert await db.scalar(select(func.count()).where(same_email)) == 1
    finally:
        async with sessions.begin() as db:
            await db.execute(
                delete(User).where(
                    (User.email == "race@example.com")
                    | (User.email.like("racer%@example.com"))
                )
            )
        await engine.dispose()

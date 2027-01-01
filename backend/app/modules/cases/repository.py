"""Queries for lost-item reports (cases).

Repositories flush but never commit: the calling service owns the transaction.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import ColumnElement, Select, or_, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.modules.cases.models import Case, CasePriority, CaseStatus

# Cases every support agent may see. All other cases are visible only to their
# assigned agent.
AGENT_QUEUE_STATUSES = (CaseStatus.WAITING_FOR_AGENT,)


@dataclass(frozen=True)
class CaseCursor:
    """Position of the last case on a page: its sort timestamp and its id."""

    timestamp: datetime
    case_id: uuid.UUID


@dataclass(frozen=True)
class CasePage:
    items: list[Case]
    next_cursor: CaseCursor | None


def _visible_to_agent(agent_id: uuid.UUID) -> ColumnElement[bool]:
    return or_(
        Case.status.in_(AGENT_QUEUE_STATUSES), Case.assigned_agent_id == agent_id
    )


def _select_cases() -> Select[tuple[Case]]:
    return select(Case).options(joinedload(Case.category, innerjoin=True))


class CaseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, case: Case) -> Case:
        """Insert a case and load its category."""
        self._session.add(case)
        await self._session.flush()
        await self._session.refresh(case, ["category"])
        return case

    async def get_for_passenger(
        self, case_id: uuid.UUID, passenger_id: uuid.UUID
    ) -> Case | None:
        return await self._session.scalar(
            _select_cases().where(Case.id == case_id, Case.passenger_id == passenger_id)
        )

    async def get_for_agent(
        self, case_id: uuid.UUID, agent_id: uuid.UUID
    ) -> Case | None:
        return await self._session.scalar(
            _select_cases().where(Case.id == case_id, _visible_to_agent(agent_id))
        )

    async def list_for_passenger(
        self, passenger_id: uuid.UUID, *, limit: int, after: CaseCursor | None = None
    ) -> CasePage:
        """List the passenger's own cases, most recently updated first."""
        query = (
            _select_cases()
            .where(Case.passenger_id == passenger_id)
            .order_by(Case.updated_at.desc(), Case.id.desc())
        )
        if after is not None:
            query = query.where(
                tuple_(Case.updated_at, Case.id) < (after.timestamp, after.case_id)
            )
        cases, has_more = await self._fetch(query, limit)
        if not has_more:
            return CasePage(cases, None)
        return CasePage(cases, CaseCursor(cases[-1].updated_at, cases[-1].id))

    async def list_for_agent(
        self,
        agent_id: uuid.UUID,
        *,
        limit: int,
        after: CaseCursor | None = None,
        status: CaseStatus | None = None,
        priority: CasePriority | None = None,
    ) -> CasePage:
        """List the waiting queue and the agent's own cases, oldest first."""
        query = (
            _select_cases()
            .where(_visible_to_agent(agent_id))
            .order_by(Case.created_at, Case.id)
        )
        if status is not None:
            query = query.where(Case.status == status)
        if priority is not None:
            query = query.where(Case.priority == priority)
        if after is not None:
            query = query.where(
                tuple_(Case.created_at, Case.id) > (after.timestamp, after.case_id)
            )
        cases, has_more = await self._fetch(query, limit)
        if not has_more:
            return CasePage(cases, None)
        return CasePage(cases, CaseCursor(cases[-1].created_at, cases[-1].id))

    async def _fetch(
        self, query: Select[tuple[Case]], limit: int
    ) -> tuple[list[Case], bool]:
        """Read one extra row to learn whether another page exists."""
        rows = list(await self._session.scalars(query.limit(limit + 1)))
        return rows[:limit], len(rows) > limit

"""Read lost-item reports for the authenticated actor supplied by the caller."""

from dataclasses import dataclass
from typing import Self

from app.modules.cases.models import CasePriority, CaseStatus
from app.modules.cases.repository import CaseCursor, CasePage, CaseRepository
from app.modules.cases.schemas import CaseSummary
from app.modules.identity.models import User, UserRole


class CaseListAccessDenied(Exception):
    """The authenticated actor cannot access the requested report list."""


@dataclass(frozen=True)
class CaseSummaryPage:
    items: list[CaseSummary]
    next_cursor: CaseCursor | None

    @classmethod
    def from_case_page(cls, page: CasePage) -> Self:
        return cls(
            items=[CaseSummary.from_case(case) for case in page.items],
            next_cursor=page.next_cursor,
        )


def _check_list_request(actor: User, required_role: UserRole, limit: int) -> None:
    if not actor.is_active or actor.role != required_role:
        raise CaseListAccessDenied
    if limit < 1:
        raise ValueError("The case page size must be positive.")


class CaseReportService:
    def __init__(self, repository: CaseRepository) -> None:
        self._repository = repository

    async def list_for_passenger(
        self, actor: User, *, limit: int, after: CaseCursor | None = None
    ) -> CaseSummaryPage:
        _check_list_request(actor, UserRole.PASSENGER, limit)
        page = await self._repository.list_for_passenger(
            actor.id, limit=limit, after=after
        )
        return CaseSummaryPage.from_case_page(page)

    async def list_for_support_agent(
        self,
        actor: User,
        *,
        limit: int,
        after: CaseCursor | None = None,
        status: CaseStatus | None = None,
        priority: CasePriority | None = None,
    ) -> CaseSummaryPage:
        _check_list_request(actor, UserRole.SUPPORT_AGENT, limit)
        page = await self._repository.list_for_agent(
            actor.id, limit=limit, after=after, status=status, priority=priority
        )
        return CaseSummaryPage.from_case_page(page)

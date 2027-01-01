"""Authenticated lost-item report routes."""

from base64 import b64decode, urlsafe_b64encode
from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.modules.auth.dependencies import get_db, require_roles, require_support_agent
from app.modules.cases.models import CasePriority, CaseStatus
from app.modules.cases.repository import CaseCursor, CaseRepository
from app.modules.cases.schemas import CaseListResponse
from app.modules.cases.service import (
    CaseListAccessDenied,
    CaseReportService,
    CaseSummaryPage,
)
from app.modules.identity.models import User, UserRole

router = APIRouter(tags=["Cases"])
PageLimit = Annotated[int, Query(ge=1, le=100)]
ReportSession = Annotated[AsyncSession, Depends(get_db)]
Passenger = Annotated[User, Depends(require_roles(UserRole.PASSENGER))]
SupportAgent = Annotated[User, Depends(require_support_agent)]


def _decode_cursor(value: str | None) -> CaseCursor | None:
    if value is None:
        return None

    try:
        # A generated cursor needs at most 96 Base64 characters.
        if len(value) > 96:
            raise ValueError
        decoded = b64decode(value, altchars=b"-_", validate=True)
        if urlsafe_b64encode(decoded).decode("ascii") != value:
            raise ValueError
        timestamp_text, case_id = decoded.decode("ascii").split("|")
        timestamp = datetime.fromisoformat(timestamp_text)
        if timestamp.utcoffset() is None:
            raise ValueError
        return CaseCursor(timestamp.astimezone(UTC), UUID(case_id))
    except (OverflowError, ValueError):
        raise AppError(400, "VALIDATION_ERROR", "Invalid report cursor.") from None


def _list_response(page: CaseSummaryPage) -> CaseListResponse:
    cursor = page.next_cursor
    next_cursor = None
    if cursor is not None:
        position = f"{cursor.timestamp.astimezone(UTC).isoformat()}|{cursor.case_id}"
        next_cursor = urlsafe_b64encode(position.encode("ascii")).decode("ascii")
    return CaseListResponse(items=page.items, next_cursor=next_cursor)


@router.get("/cases", response_model=CaseListResponse)
async def list_passenger_reports(
    actor: Passenger,
    session: ReportSession,
    limit: PageLimit = 20,
    cursor: str | None = None,
) -> CaseListResponse:
    service = CaseReportService(CaseRepository(session))
    try:
        page = await service.list_for_passenger(
            actor, limit=limit, after=_decode_cursor(cursor)
        )
    except CaseListAccessDenied:
        raise AppError(403, "FORBIDDEN", "You cannot list passenger reports.") from None
    return _list_response(page)


@router.get("/support/cases", response_model=CaseListResponse)
async def list_support_reports(
    actor: SupportAgent,
    session: ReportSession,
    limit: PageLimit = 20,
    cursor: str | None = None,
    status: CaseStatus | None = None,
    priority: CasePriority | None = None,
) -> CaseListResponse:
    service = CaseReportService(CaseRepository(session))
    try:
        page = await service.list_for_support_agent(
            actor,
            limit=limit,
            after=_decode_cursor(cursor),
            status=status,
            priority=priority,
        )
    except CaseListAccessDenied:
        raise AppError(403, "FORBIDDEN", "You cannot list support reports.") from None
    return _list_response(page)

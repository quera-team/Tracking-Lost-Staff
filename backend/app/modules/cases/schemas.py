"""Allow-listed projections for lost-item report reads."""

from datetime import datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, JsonValue

from app.modules.cases.models import Case, CasePriority, CaseStatus


class CaseItemSummary(BaseModel):
    category_id: UUID
    category: str
    attributes: dict[str, JsonValue]


class CaseSummary(BaseModel):
    id: UUID
    case_number: str
    status: CaseStatus
    priority: CasePriority
    title: str
    description: str
    item: CaseItemSummary
    trip_id: UUID | None = None
    assigned_agent_id: UUID | None = None
    version: int
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_case(cls, case: Case) -> Self:
        return cls(
            id=case.id,
            case_number=case.case_number,
            status=CaseStatus(case.status),
            priority=CasePriority(case.priority),
            title=case.title,
            description=case.description,
            item=CaseItemSummary(
                category_id=case.category_id,
                category=case.category.title,
                attributes=case.item_attributes,
            ),
            trip_id=case.trip_id,
            assigned_agent_id=case.assigned_agent_id,
            version=case.version,
            created_at=case.created_at,
            updated_at=case.updated_at,
        )


class CaseListResponse(BaseModel):
    items: list[CaseSummary]
    next_cursor: str | None = None

"""Lost-item report API tests with WP1 authentication and migrated PostgreSQL."""

from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.modules.cases.models import CasePriority, CaseStatus
from app.modules.identity.models import UserRole
from tests.support import execute_sql

PASSENGER_REPORTS = "/api/v1/cases"
SUPPORT_REPORTS = "/api/v1/support/cases"
PASSWORD = "ReportTestPassword123!"


def login(client: TestClient, email: str) -> tuple[UUID, dict[str, str]]:
    response = client.post(
        "/api/v1/auth/login", json={"email": email, "password": PASSWORD}
    )
    assert response.status_code == 200
    data = response.json()
    return UUID(data["user"]["id"]), {"Authorization": f"Bearer {data['access_token']}"}


@pytest.fixture
def category_id(clean_database: str) -> UUID:
    identifier = uuid4()
    execute_sql(
        clean_database,
        "INSERT INTO item_categories (id, code, title) VALUES (:id, 'KEYS', 'Keys')",
        {"id": identifier},
    )
    return identifier


def insert_report(
    database_url: str,
    passenger_id: UUID,
    category_id: UUID,
    *,
    title: str = "Lost keys",
    status: CaseStatus = CaseStatus.AI_ACTIVE,
    priority: CasePriority = CasePriority.NORMAL,
    assigned_agent_id: UUID | None = None,
) -> str:
    identifier = uuid4()
    execute_sql(
        database_url,
        """
        INSERT INTO cases (
            id, passenger_id, category_id, title, description, status, priority,
            assigned_agent_id
        ) VALUES (
            :id, :passenger_id, :category_id, :title, 'Left on the back seat',
            :status, :priority, :assigned_agent_id
        )
        """,
        {
            "id": identifier,
            "passenger_id": passenger_id,
            "category_id": category_id,
            "title": title,
            "status": status,
            "priority": priority,
            "assigned_agent_id": assigned_agent_id,
        },
    )
    return str(identifier)


def test_passenger_listing_scopes_both_pages_to_the_current_user(
    client: TestClient,
    create_user: Callable[..., str],
    clean_database: str,
    category_id: UUID,
) -> None:
    passenger_id, headers = login(
        client,
        create_user(
            email="passenger@example.com", password=PASSWORD, role=UserRole.PASSENGER
        ),
    )
    other_id, _ = login(
        client,
        create_user(
            email="other@example.com", password=PASSWORD, role=UserRole.PASSENGER
        ),
    )
    first = insert_report(
        clean_database, passenger_id, category_id, title="First report"
    )
    second = insert_report(
        clean_database, passenger_id, category_id, title="Second report"
    )
    insert_report(
        clean_database, other_id, category_id, title="Another passenger's report"
    )

    page = client.get(PASSENGER_REPORTS, headers=headers, params={"limit": 1})
    assert page.status_code == 200
    cursor = page.json()["next_cursor"]
    assert cursor
    next_page = client.get(
        PASSENGER_REPORTS, headers=headers, params={"limit": 1, "cursor": cursor}
    )

    assert next_page.status_code == 200
    assert next_page.json()["next_cursor"] is None
    items = page.json()["items"] + next_page.json()["items"]
    assert [item["id"] for item in items] == [second, first]
    for item in items:
        assert set(item) == {
            "id",
            "case_number",
            "status",
            "priority",
            "title",
            "description",
            "item",
            "trip_id",
            "assigned_agent_id",
            "version",
            "created_at",
            "updated_at",
        }
        assert item["item"] == {
            "category_id": str(category_id),
            "category": "Keys",
            "attributes": {},
        }


def test_support_listing_applies_visibility_before_filters(
    client: TestClient,
    create_user: Callable[..., str],
    clean_database: str,
    category_id: UUID,
) -> None:
    passenger_id, _ = login(
        client,
        create_user(
            email="passenger@example.com", password=PASSWORD, role=UserRole.PASSENGER
        ),
    )
    agent_id, headers = login(client, create_user(password=PASSWORD))
    colleague_id, _ = login(
        client, create_user(email="colleague@example.com", password=PASSWORD)
    )
    waiting = insert_report(
        clean_database, passenger_id, category_id, status=CaseStatus.WAITING_FOR_AGENT
    )
    mine = insert_report(
        clean_database,
        passenger_id,
        category_id,
        status=CaseStatus.IN_PROGRESS,
        priority=CasePriority.URGENT,
        assigned_agent_id=agent_id,
    )
    insert_report(
        clean_database,
        passenger_id,
        category_id,
        status=CaseStatus.IN_PROGRESS,
        priority=CasePriority.URGENT,
        assigned_agent_id=colleague_id,
    )
    insert_report(clean_database, passenger_id, category_id)

    response = client.get(SUPPORT_REPORTS, headers=headers)
    filtered = client.get(
        SUPPORT_REPORTS,
        headers=headers,
        params={"status": "IN_PROGRESS", "priority": "URGENT"},
    )

    assert response.status_code == filtered.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [waiting, mine]
    assert [item["id"] for item in filtered.json()["items"]] == [mine]


@pytest.mark.parametrize("path", [PASSENGER_REPORTS, SUPPORT_REPORTS])
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer invalid-token"}])
def test_report_listing_rejects_missing_and_invalid_tokens(
    client: TestClient, path: str, headers: dict[str, str]
) -> None:
    response = client.get(path, headers=headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_report_lists_reject_wrong_roles_and_recheck_account_status(
    client: TestClient, create_user: Callable[..., str], clean_database: str
) -> None:
    passenger_id, passenger_headers = login(
        client,
        create_user(
            email="passenger@example.com", password=PASSWORD, role=UserRole.PASSENGER
        ),
    )
    _, agent_headers = login(client, create_user(password=PASSWORD))

    for path, headers in [
        (SUPPORT_REPORTS, passenger_headers),
        (PASSENGER_REPORTS, agent_headers),
    ]:
        response = client.get(path, headers=headers)
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "FORBIDDEN"

    execute_sql(
        clean_database,
        "UPDATE users SET is_active = false WHERE id = :id",
        {"id": passenger_id},
    )
    response = client.get(PASSENGER_REPORTS, headers=passenger_headers)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


@pytest.mark.parametrize(
    ("path", "role", "params"),
    [
        (PASSENGER_REPORTS, UserRole.PASSENGER, {"limit": 0}),
        (PASSENGER_REPORTS, UserRole.PASSENGER, {"limit": 101}),
        (PASSENGER_REPORTS, UserRole.PASSENGER, {"cursor": "invalid!"}),
        (SUPPORT_REPORTS, UserRole.SUPPORT_AGENT, {"status": "UNKNOWN"}),
        (SUPPORT_REPORTS, UserRole.SUPPORT_AGENT, {"priority": "UNKNOWN"}),
    ],
)
def test_report_lists_use_the_shared_validation_error_envelope(
    client: TestClient,
    create_user: Callable[..., str],
    path: str,
    role: UserRole,
    params: dict[str, int | str],
) -> None:
    _, headers = login(client, create_user(password=PASSWORD, role=role))
    response = client.get(
        path, headers={**headers, "X-Request-ID": "report-validation"}, params=params
    )

    assert response.status_code == 400
    assert response.headers["X-Request-ID"] == "report-validation"
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "request_id", "details"}
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["request_id"] == "report-validation"

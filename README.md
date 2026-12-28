# tracking-lost-staff

## Software Architecture Document — 4+1 View Model

**Project:** Lost & Found Tracking Application  
**Architecture Model:** Kruchten 4+1 View Model  
**Document Status:** Draft — For Team Review  
**Version:** 0.1  
**Project Manager:** [Your Name]  
**Team Members:** [Developer 1–6]  

---

# 1. Introduction

## 1.1 Purpose

This document describes the software architecture of the Lost & Found Tracking System using the 4+1 View Model.

The objective is to establish a shared architectural understanding between developers and define the responsibilities, components, interactions and deployment structure of the application.

The architecture will guide implementation, integration, testing and future maintenance.

## 1.2 Project Overview

The Lost & Found Tracking System is a web application that helps passengers report lost belongings and enables support agents to identify, reserve and deliver found items.

The system provides three main actors:

- **Passenger:** Reports lost belongings, communicates with the AI assistant and follows the case.
- **Support Agent:** Reviews cases, communicates with passengers, registers found items, compares reports and manages reservations.
- **AI Assistant:** Asks follow-up questions, generates streaming responses and summarizes conversations for support agents.

## 1.3 Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Programming Language | TypeScript |
| UI Framework | Tailwind CSS |
| Backend | FastAPI |
| Data Validation | Pydantic |
| ORM | SQLAlchemy Async |
| Database | PostgreSQL |
| Database Migrations | Alembic |
| AI Integration | OpenAI SDK / HTTPX |
| API Documentation | FastAPI OpenAPI |
| Testing | Pytest |

---

# 2. Logical View

## 2.1 Overview

The Logical View describes the main domain entities, their relationships and the business responsibilities of the system.

The application follows a modular domain design with the following main components:

- Authentication and Authorization
- Trip Management
- Case Management
- Chat Management
- Support Management
- Lost & Found Management
- AI Assistant

## 2.2 Main Domain Entities

| Entity | Description |
|---|---|
| User | Represents passengers and support agents. |
| Trip | Represents a passenger's trip. |
| Case | Represents a passenger's lost-item report and support process. |
| Message | Stores passenger, AI and support-agent messages. |
| InternalNote | Stores private notes written by support agents. |
| FoundItem | Represents a physical item found by a driver. |
| DriverReport | Represents a report describing a found item. |
| Reservation | Represents an item's reservation for a case. |
| CaseEvent | Stores the history of important case operations. |
| ChatSummary | Stores AI-generated conversation summaries. |

## 2.3 Entity Relationships

The main relationships are:

- A passenger can have multiple trips.
- A passenger can create multiple cases.
- A trip can be associated with multiple cases.
- A case contains multiple messages.
- A case can contain multiple internal notes.
- A physical found item can have multiple driver reports.
- A physical found item can have multiple historical reservations.
- A case can have multiple historical reservations.
- A case has an assigned support agent while it is being handled.
- Important case operations are recorded in the case history.

Multiple driver reports may describe the same physical item. Therefore, a driver report and a physical found item must be modeled as separate entities.

## 2.4 Business Rules

The following business rules must be enforced by the backend and database:

1. Passengers can only access their own trips, cases and messages.
2. Only one support agent can own a case at a time.
3. Only the assigned agent can perform restricted operations on a case.
4. A physical found item can have only one active reservation.
5. Multiple driver reports can reference the same physical item.
6. Delivered items cannot be reserved or delivered again.
7. Reservation cancellation requires a reason.
8. Important operations must be recorded in the case history.
9. Private driver information and internal notes must not be exposed to passengers or the AI assistant.
10. Repeated requests must not produce duplicate business operations.

## 2.5 Reservation Lifecycle

A reservation follows this lifecycle:

```text
AVAILABLE
    |
    v
 RESERVED
    |
    +-------> CANCELLED
    |
    +-------> DELIVERED
```

The database must guarantee that a physical item has at most one active reservation.

A database constraint must enforce this rule independently of frontend and backend availability checks.

---

# 3. Development View

## 3.1 Overview

The Development View describes the organization of the source code, modules, packages and their dependencies.

The system follows a **Modular Monolithic Architecture**.

All backend modules run within one FastAPI application and use one shared PostgreSQL database.

This approach allows independent development of business features while keeping deployment and integration simple.

## 3.2 Backend Architecture

The backend is organized into independent business modules.

```text
backend/
│
├── app/
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── dependencies.py
│   │   └── exceptions.py
│   │
│   ├── database/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── modules/
│   │   ├── auth/
│   │   ├── trips/
│   │   ├── cases/
│   │   ├── chat/
│   │   ├── support/
│   │   ├── lost_found/
│   │   └── ai/
│   │
│   └── common/
│       ├── enums.py
│       └── pagination.py
│
├── migrations/
├── tests/
├── requirements.txt
└── alembic.ini
```

Each business module follows a consistent internal structure:

| Layer | Responsibility |
|---|---|
| Router | Handles HTTP requests and responses. |
| Schema | Defines request and response validation. |
| Service | Implements business logic. |
| Repository | Handles database queries. |
| Model | Defines SQLAlchemy database entities. |

Business rules must be implemented in service layers rather than directly inside API route handlers.

## 3.3 Frontend Architecture

The frontend uses a feature-based structure.

```text
frontend/
│
├── src/
│   ├── app/
│   │   ├── router.tsx
│   │   └── providers.tsx
│   │
│   ├── features/
│   │   ├── auth/
│   │   ├── trips/
│   │   ├── passenger/
│   │   ├── chat/
│   │   ├── support/
│   │   └── lost-found/
│   │
│   ├── components/
│   ├── hooks/
│   ├── services/
│   ├── types/
│   └── utils/
│
└── package.json
```

Each feature is responsible for its own UI, API integration, state management and feature-specific components.

## 3.4 Team Responsibilities

| Team | Members | Responsibilities |
|---|---|---|
| Team A | Developer 1, Developer 2 | Authentication, trips and passenger workflow |
| Team B | Developer 3, Developer 4 | Cases, chat, AI and support |
| Team C | Developer 5, Developer 6 | Lost & Found, matching and reservations |

All teams are responsible for implementing frontend, backend, database integration and tests for their assigned features.

Shared domain models and API contracts must be agreed upon before parallel implementation.

---

# 4. Process View

## 4.1 Overview

The Process View describes runtime behavior, communication between components and handling of concurrent operations.

The main communication mechanisms are:

- REST APIs for normal application operations.
- Server-Sent Events (SSE) for AI streaming and real-time updates.
- PostgreSQL transactions for critical business operations.
- Idempotency keys for retryable requests.

## 4.2 Passenger Reporting Workflow

1. Passenger authenticates.
2. Passenger selects a trip.
3. Passenger creates a lost-item case.
4. Backend stores the case and initial message.
5. AI assistant processes the conversation.
6. AI response is streamed to the passenger.
7. Passenger can request human support.

The passenger's original message must remain stored even if AI processing fails.

Incomplete AI responses must not be stored as completed responses.

## 4.3 Support Case Assignment

When multiple agents attempt to accept the same case:

1. Both requests reach the backend.
2. Backend performs an atomic assignment operation.
3. Database allows only one successful assignment.
4. The successful agent becomes the case owner.
5. The other agent receives a conflict response.
6. AI streaming is stopped after successful human assignment.

Opening a case must not automatically stop AI streaming.

## 4.4 Item Reservation

When two agents attempt to reserve the same physical item:

1. Both reservation requests reach the backend.
2. Backend validates case ownership.
3. Database checks reservation availability.
4. Reservation is inserted within a transaction.
5. Item status and case history are updated.
6. Database commits the transaction.
7. The unsuccessful request receives a conflict response.

The database must enforce uniqueness of active reservations for a physical item.

## 4.5 Delivery Transaction

Delivery must be implemented as an atomic database transaction.

The following operations must succeed together:

1. Validate agent authorization.
2. Verify active reservation.
3. Mark reservation as delivered.
4. Mark physical item as delivered.
5. Close the passenger case.
6. Record the delivery event.
7. Insert the delivery confirmation into the passenger chat.

If any database operation fails, the transaction must roll back.

After successful commit, connected clients receive updated information.

## 4.6 Idempotency

Retryable operations must use unique request identifiers.

The backend must recognize repeated requests and return their existing result instead of performing the same operation again.

This applies to:

- Passenger messages.
- Agent assignment.
- Reservation operations.
- Reservation cancellation.
- Delivery confirmation.

---

# 5. Physical View

## 5.1 Overview

The Physical View describes the deployment environment and communication between infrastructure components.

The proposed deployment consists of a frontend, backend application and PostgreSQL database.

The AI provider is an external service.

## 5.2 Deployment Components

| Component | Responsibility |
|---|---|
| Web Browser | Runs the React application. |
| Nginx / Reverse Proxy | Handles HTTPS and routes requests. |
| FastAPI Application | Handles APIs and business operations. |
| PostgreSQL | Provides persistent data storage. |
| AI Provider | Generates AI responses and summaries. |

AI processing can initially run asynchronously within the backend execution environment. A separate worker service may be introduced if needed.

## 5.3 Network Communication

| Source | Destination | Protocol |
|---|---|---|
| Browser | Backend | HTTPS / REST |
| Browser | Backend | HTTPS / SSE |
| Backend | PostgreSQL | PostgreSQL protocol |
| Backend | AI Provider | HTTPS |

## 5.4 Security Requirements

- JWT-based authentication.
- Password hashing.
- Backend authorization checks.
- HTTPS for application communication.
- API keys stored in backend environment variables.
- `.env` excluded from Git.
- Database access restricted to trusted application components.
- No private driver information exposed to passengers or the AI model.

## 5.5 Development Deployment

Docker Compose may be used to run PostgreSQL and the application locally.

The application must support a test mode that does not require an external AI API key.

---

# 6. +1 Scenarios

The scenarios connect the four architectural views and demonstrate that the architecture supports the required system behavior.

## Scenario 1: Passenger Reports a Lost Item

**Actors:** Passenger, Backend, Database, AI Assistant.

1. Passenger logs in.
2. Passenger selects a trip.
3. Passenger submits a lost-item report.
4. Backend creates the case and stores the first message.
5. AI assistant asks a follow-up question.
6. Passenger receives the response through SSE.

**Expected Result:** The report is stored and the passenger can access only their own case.

## Scenario 2: Two Agents Accept the Same Case

**Actors:** Two Support Agents, Backend, Database.

1. Case enters the waiting-for-agent queue.
2. Both agents attempt to accept the case.
3. Backend performs atomic assignment.
4. Only one assignment succeeds.
5. The other agent receives a conflict response.

**Expected Result:** Exactly one agent owns the case.

## Scenario 3: Two Passengers Want the Same Item

**Actors:** Two Support Agents, Backend, Database.

1. Agent A requests reservation for Case 14.
2. Agent B requests reservation for Case 15.
3. Both requests arrive simultaneously.
4. Database processes reservation transactions.
5. Only one active reservation is created.

**Expected Result:** The physical item has exactly one active reservation, and the other case remains open.

## Scenario 4: Duplicate Driver Reports

**Actors:** Support Agent, Backend, Database.

1. Driver report F-71 is registered.
2. Driver report F-82 is registered.
3. Support agent confirms both reports describe the same physical item.
4. Both reports are associated with one physical item.
5. Searching either tracking code returns the same reservation state.

**Expected Result:** Multiple tracking codes can reference one physical item without allowing multiple active reservations.

## Scenario 5: Agent Transfers a Case

**Actors:** Agent A, Agent B, Backend, Database.

1. Agent A owns a case.
2. Agent A transfers the case to Agent B.
3. Backend updates ownership and records the event.
4. Connected clients receive the latest ownership state.
5. Agent A attempts to send a message using an old browser state.

**Expected Result:** Agent B remains the owner, and Agent A's restricted request is rejected.

## Scenario 6: Server Failure During Delivery

**Actors:** Support Agent, Backend, Database, Passenger.

1. Agent confirms delivery.
2. Backend starts a database transaction.
3. A failure occurs before transaction commit.
4. Database rolls back all delivery changes.
5. The agent retries the operation after recovery.

Alternatively, if the transaction committed but the HTTP response was lost, retrying must return the already-recorded result.

**Expected Result:** Delivery is either completely rolled back or completely committed, never partially recorded. Delivery confirmation must not be duplicated.

---

# 7. Architecture Decisions

| ID | Decision | Rationale |
|---|---|---|
| ADR-001 | Modular Monolith | Keeps development and deployment simple. |
| ADR-002 | PostgreSQL | Supports relational data and transactions. |
| ADR-003 | REST + SSE | Supports application operations and streaming. |
| ADR-004 | Separate FoundItem and DriverReport entities | Supports multiple reports for one physical item. |
| ADR-005 | Database-enforced reservation uniqueness | Prevents duplicate active reservations. |
| ADR-006 | Idempotency keys | Prevents duplicated operations during retries. |
| ADR-007 | Atomic delivery transaction | Maintains consistency across delivery-related records. |
| ADR-008 | Mockable AI integration | Allows offline testing without API credentials. |

---

# 8. Non-Functional Requirements

| Requirement | Expected Behavior |
|---|---|
| Security | Enforce user identity and role permissions on the backend. |
| Data Integrity | Prevent duplicate active reservations. |
| Reliability | Preserve passenger reports when AI fails. |
| Concurrency | Handle simultaneous assignment and reservation requests safely. |
| Consistency | Keep delivery-related database records synchronized. |
| Real-time Updates | Show new messages and assignment changes within two seconds. |
| Testability | Support offline tests without API keys or Internet access. |
| Maintainability | Keep business modules separated and documented. |

---

# 9. Testing Strategy

The following scenarios must be tested automatically:

1. Passenger access restrictions.
2. Duplicate message submission.
3. Concurrent case assignment.
4. AI response interruption.
5. Concurrent item reservation.
6. Repeated reservation cancellation.
7. Duplicate driver-report merging.
8. Database failure during delivery.
9. Connection loss after successful delivery.
10. Four simultaneous chat sessions.

Tests must verify both API responses and database state.

AI tests must use a mock implementation and must not require external network access or real API credentials.

---

# 10. Conclusion

The proposed architecture uses a modular monolithic design with clearly separated business responsibilities.

The 4+1 View Model provides a common understanding of the system:

- Logical View defines the business domain.
- Development View organizes the source code.
- Process View describes runtime interactions and concurrency.
- Physical View describes deployment and infrastructure.
- Scenarios validate the complete architecture through real application workflows.

This architecture is intended to provide a maintainable, testable and reliable foundation for the Lost & Found Tracking System.

All implementation decisions and diagrams must be reviewed and updated as the project develops.

---

**Document Owner:** [Project Manager]  
**Technical Reviewers:** [Developer 1–6]  
**Last Updated:** [Date]  
**Approval Status:** Pending Team Review
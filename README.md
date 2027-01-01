# Tracking Lost Staff

**Project:** Lost & Found Tracking System
**Architecture:** Modular monolith, documented with the 4+1 View Model
**Status:** Consolidation baseline; product and architecture decisions remain subject to the decision register

## 1. Introduction

### 1.1 Purpose

This repository contains the architecture, contracts, development workflow, and review evidence for the Lost & Found Tracking System. This README is the repository entry point. Normative rules live in the canonical documents linked below.

### 1.2 Project Overview

The system helps passengers report lost belongings and helps support agents identify, reserve, and deliver found items. The AI assistant asks follow-up questions, streams responses, and prepares conversation summaries for support agents.

The three actors are:

- **Passenger:** reports lost items, talks to the AI assistant, and follows their case.
- **Support Agent:** reviews cases, communicates with passengers, records found items, compares reports, reserves items, and records delivery.
- **AI Assistant:** asks follow-up questions and produces summaries under server-side authorization and privacy controls.

See [product-requirements.md](docs/architecture/product-requirements.md) for the consolidated product scope and workflows.

### 1.3 Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS |
| Backend | FastAPI, Pydantic |
| ORM | SQLAlchemy Async |
| Database | PostgreSQL |
| Migrations | Alembic |
| AI integration | Provider-independent adapter; OpenAI SDK/HTTPX may implement it |
| API documentation | FastAPI OpenAPI |
| Testing | Pytest |

## 2. Logical View

The domain is described in [domain-model.md](docs/architecture/domain-model.md). The canonical entities are users, vehicles, trips, item categories, cases, case assignments, messages, internal notes, case events, model runs, chat summaries, found items, driver reports, case-item matches, item events, reservations, and idempotency records.

The core invariants are defined in [business-rules.md](docs/architecture/business-rules.md). The database implementation is defined in [database-design.md](docs/architecture/database-design.md).

### 2.5 Reservation Lifecycle

Found-item availability is derived from reservations and item eligibility. A reservation moves from `ACTIVE` to `CANCELLED` or `DELIVERED`; a physical item may have at most one active reservation and may not be reserved again after delivery. The exact lifecycle and constraints are in [business-rules.md](docs/architecture/business-rules.md#reservation-concurrency) and [database-design.md](docs/architecture/database-design.md#5-constraints-and-indexes).

## 3. Development View

### 3.1 Overview

The backend is a modular monolith: one FastAPI application, one PostgreSQL database, and business modules separated by service and persistence boundaries. Module ownership and shared-interface rules are defined in [architecture-decisions.md](docs/architecture/architecture-decisions.md#adr-010-team-model-and-module-ownership).

### 3.2 Backend Architecture

The backend uses router, schema, service, repository, and model layers. Business rules belong in services; database queries belong in repositories or the module's approved persistence boundary. The current repository may not yet contain the full package structure described in the architecture documents.

### 3.3 Frontend Architecture

The frontend uses feature-oriented React and TypeScript modules. API calls belong in a shared client layer. The frontend treats the backend as authoritative for authentication, ownership, reservation, delivery, and stale-response handling.

### 3.4 Team Responsibilities

Team ownership and integration boundaries are defined in [multi-agent-workflow.md](docs/development/multi-agent-workflow.md) and [architecture-decisions.md](docs/architecture/architecture-decisions.md#adr-010-team-model-and-module-ownership).

## 4. Process View

### 4.1 Overview

REST handles commands and queries. SSE handles AI streaming. PostgreSQL transactions and row locks protect contested operations. Database-backed idempotency records protect retries across process restarts. See [api-contracts.md](docs/architecture/api-contracts.md) and [security-requirements.md](docs/architecture/security-requirements.md).

### 4.2 Passenger Reporting Workflow

Passenger reporting, AI follow-up, and support escalation are specified in [product-requirements.md](docs/architecture/product-requirements.md#31-passenger-reporting-workflow). The passenger's original message is persisted before AI invocation and survives AI failure.

### 4.3 Support Case Assignment

Case claim and transfer are atomic. A case has at most one current assignment, and only the current owner may perform owner-only operations. See [business-rules.md](docs/architecture/business-rules.md#case-ownership).

### 4.4 Item Reservation

Reservation checks the current case owner, item eligibility, recipient, and active-reservation constraint inside one transaction. See [business-rules.md](docs/architecture/business-rules.md#reservation-concurrency).

### 4.5 Delivery Transaction

Delivery locks the item and active reservation, verifies the current owner and recipient, transitions the reservation, closes the case, ends the assignment, appends the event, inserts one confirmation message, and stores the idempotency result in one transaction. See [business-rules.md](docs/architecture/business-rules.md#atomic-delivery) and [database-design.md](docs/architecture/database-design.md#6-transactions-and-locking).

### 4.6 Idempotency

Retryable commands use durable `idempotency_records` scoped by actor, operation, and request key. Messages use a stable `client_message_id`. See [api-contracts.md](docs/architecture/api-contracts.md#4-idempotency-contract) and [security-requirements.md](docs/architecture/security-requirements.md#7-idempotency-and-replay).

## 5. Physical View

### 5.1 Overview

The proposed deployment contains a browser, reverse proxy, FastAPI application, PostgreSQL database, and external AI provider. Deployment and operations documentation is deferred under D-025 in [decision-register.md](docs/architecture/decision-register.md#d-025--deployment-and-operations-documentation) until deployment target, environment ownership, backup and retention, and operational requirements are approved.

### 5.2 Deployment Components

| Component | Responsibility |
|---|---|
| Web browser | Runs the React application |
| Reverse proxy | Terminates HTTPS and routes requests |
| FastAPI application | Serves APIs, SSE, and business operations |
| PostgreSQL | Stores authoritative workflow state and constraints |
| AI provider | Generates AI responses and summaries through the backend adapter |

### 5.3 Network Communication

| Source | Destination | Protocol |
|---|---|---|
| Browser | Backend | HTTPS / REST |
| Browser | Backend | HTTPS / SSE |
| Backend | PostgreSQL | PostgreSQL protocol |
| Backend | AI provider | HTTPS |

### 5.4 Security Requirements

Authentication, object-level authorization, privacy boundaries, concurrency, idempotency, recovery, and stale-client requirements are defined in [security-requirements.md](docs/architecture/security-requirements.md).

## 6. +1 Scenarios

The canonical scenarios are:

1. Passenger reports a lost item.
2. Two agents claim the same case.
3. Two cases compete for one physical item.
4. Duplicate driver reports identify one physical item.
5. An agent transfers a case while an old browser state remains open.
6. Server failure or response loss occurs during delivery.

The scenario behavior and acceptance conditions are defined in [product-requirements.md](docs/architecture/product-requirements.md#7-scenarios) and [testing-strategy.md](docs/architecture/testing-strategy.md).

## 7. Architecture Decisions

Architecture decision records are maintained in [architecture-decisions.md](docs/architecture/architecture-decisions.md). All product and architecture choices and their approval evidence are tracked in [decision-register.md](docs/architecture/decision-register.md) (§ Approval log). Do not treat a proposed decision as approved until its register entry is marked `APPROVED` with recorded approval evidence and date.

Decision authority, governance roles, register fields, status definitions, and the approval workflow are defined in [decision-register.md § Decision authority and governance](docs/architecture/decision-register.md#decision-authority-and-governance). The Project Manager currently also serves as Project Owner; the Project Owner has final authority to approve or reject architecture decisions, while the Project Manager coordinates decisions and maintains the register. Technical Authority, Security Reviewer, Domain Owners, and the decision-level Independent Reviewer remain `UNKNOWN` until explicitly assigned. Architecture decision review, technical and security review, and independent human Pull Request review are separate requirements; AI review is advisory.

## 8. Non-Functional Requirements

The consolidated non-functional requirements are in [product-requirements.md](docs/architecture/product-requirements.md#6-non-functional-requirements). Security requirements are in [security-requirements.md](docs/architecture/security-requirements.md), and test gates are in [testing-strategy.md](docs/architecture/testing-strategy.md).

## 9. Testing Strategy

The required unit, PostgreSQL integration, concurrency, failure, retry, restart, privacy, and stale-client tests are defined in [testing-strategy.md](docs/architecture/testing-strategy.md).

## 10. Documentation Authority

Each subject has one authoritative document:

| Subject | Authoritative document |
|---|---|
| Product requirements | [product-requirements.md](docs/architecture/product-requirements.md) |
| Business rules | [business-rules.md](docs/architecture/business-rules.md) |
| Domain model | [domain-model.md](docs/architecture/domain-model.md) |
| Database design | [database-design.md](docs/architecture/database-design.md) |
| API contracts | [api-contracts.md](docs/architecture/api-contracts.md) |
| Architecture decisions | [architecture-decisions.md](docs/architecture/architecture-decisions.md) |
| Security requirements | [security-requirements.md](docs/architecture/security-requirements.md) |
| Testing strategy | [testing-strategy.md](docs/architecture/testing-strategy.md) |
| Decision management and governance | [decision-register.md](docs/architecture/decision-register.md) (decision authority, governance roles, status definitions, register fields, and approval workflow) |
| Development workflow | [.github/GITFLOW.md](.github/GITFLOW.md), [ai-agent-policy.md](docs/development/ai-agent-policy.md), [coding-standards.md](docs/development/coding-standards.md), [multi-agent-workflow.md](docs/development/multi-agent-workflow.md) |
| Review evidence | [docs/reviews/](docs/reviews/) |
| Historical proposals and consolidation records | [docs/archive/](docs/archive/) (traceability only; non-normative) |

## 11. Status and Open Decisions

This repository is in an architecture consolidation baseline. The canonical documents use one vocabulary and one proposed 17-table schema baseline. Approved decisions (D-007, D-010, D-014, D-015, D-018, D-019, D-020, D-023, D-025, and D-026) are recorded with approval evidence and dates in [decision-register.md § Approval log](docs/architecture/decision-register.md#approval-log). Product decisions such as trip requirement, reservation expiry, receipt replay after ownership changes (D-008), authentication identifier (D-011), AI context retention (D-013), idempotency retention (D-016), stale-client transport (D-017), and schema approval (D-021) remain unapproved in [decision-register.md](docs/architecture/decision-register.md). Required reviewer roles for the eight newly approved decisions remain `UNKNOWN` with no documented review evidence; see § Approval log for the residual governance gap.

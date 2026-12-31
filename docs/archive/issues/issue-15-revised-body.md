# [UPD] : consolidate architecture, database schema, API contracts and security requirements

> **Archived planning record:** This Issue #15 body is historical. Active requirements are in `docs/architecture/`; see [documentation-audit-report.md](../consolidation-2026-12-30/documentation-audit-report.md) and [decision-register.md](../../architecture/decision-register.md).

## Objective

Use the completed reviews from Issues #11 and #14 and the Backend Security Review to establish one consistent, implementation-ready architecture baseline for the Lost & Found Tracking System.

This is a documentation and decision task. Application implementation, ORM models, migrations, and endpoints are out of scope.

The Project Manager is coordinating and approving this work independently. Agreement from all six developers is not a completion requirement. Technical evidence, explicit decision records, and PM approval are required.

## Inputs

- Issue #11 — Database Architecture Review
- Issue #14 — Cross-architecture Review
- Backend Security Review dated 2026-12-30
- `docs/architecture/database-design.md`
- `docs/architecture/database_schema.md`
- `docs/architecture/api-contracts.md`
- `docs/architecture/domain-model.md`
- `docs/architecture/business-rules.md`
- `docs/architecture/architecture-decisions.md`
- `docs/architecture/testing-strategy.md`
- `docs/development/ai-agent-policy.md`
- `docs/development/coding-standards.md`

## Scope

### 1. Decision register

Create `docs/architecture/decision-register.md`.

Record product and architecture decisions, recommendations, alternatives, status, approval, and impacted documents. Do not mark a proposal as approved without explicit PM approval.

Resolve all P0 decisions before declaring the architecture implementation-ready.

### 2. Security requirements

Create `docs/architecture/security-requirements.md`.

Consolidate authentication, object-level authorization, current-owner enforcement, internal-note privacy, driver-data privacy, AI context isolation, idempotency, concurrency, recovery, and stale-client requirements.

### 3. Canonical document consolidation

Update the existing canonical documents:

- `database-design.md`
- `api-contracts.md`
- `domain-model.md`
- `business-rules.md`
- `architecture-decisions.md`
- `testing-strategy.md`

Resolve conflicts in entity names, IDs, fields, nullability, status values, lifecycle transitions, authorization, idempotency, SSE, and transaction boundaries.

`database_schema.md` currently describes a legacy 16-table schema and conflicts with the newer proposal. Mark it clearly as historical or replace it with a canonical schema reference. Do not leave two competing definitions.

### 4. Architecture approval report

Create `docs/architecture/architecture-approval-report.md` containing:

- Source reviews and documents examined.
- Decisions approved and still open.
- Canonical schema/API changes.
- Security invariants.
- Cross-document consistency results.
- Remaining blockers and accepted risks.
- PM approval status.

## Required decision areas

At minimum, resolve or explicitly block:

1. Trip requirement for case creation.
2. Case-to-lost-item cardinality.
3. Multiple cases referring to one found item.
4. Duplicate physical-item identity and reconciliation.
5. Reservation expiration and cancellation.
6. Delivery meaning and proof requirements.
7. Receipt replay after ownership changes.
8. Current-owner pointer and assignment history consistency.
9. JWT and refresh-token scheme.
10. Email versus username.
11. Former-agent access.
12. AI context allow-list and prompt retention.
13. SSE scope and reconnect semantics.
14. Transactional outbox requirement.
15. Idempotency retention and replay authorization.
16. Resource versioning and stale writes.
17. Case lifecycle, duplicate cases, and reopening.
18. Support-agent workload and supervisor role.

## Acceptance Criteria

- [ ] `decision-register.md` exists and records all required decisions.
- [ ] Every decision has status, recommendation, alternatives, and impacted documents.
- [ ] All P0 decisions are approved or explicitly recorded as blockers.
- [ ] `security-requirements.md` exists and maps security invariants to testable requirements.
- [ ] Database design and domain model define the same entities, fields, keys, relationships, and nullability.
- [ ] API contracts match the approved domain and database model.
- [ ] Every status has an explicit transition policy.
- [ ] Authorization is defined at object/service level.
- [ ] Privacy boundaries distinguish passenger, support, and AI contexts.
- [ ] Physical-item identity and reservation uniqueness are addressed separately.
- [ ] Idempotency scope, fingerprinting, retention, and replay authorization are defined.
- [ ] Delivery transaction and receipt replay are defined.
- [ ] SSE and notification guarantees are explicit.
- [ ] Critical invariants map to concrete PostgreSQL integration/concurrency tests.
- [ ] Legacy schema documentation is clearly marked or replaced.
- [ ] `architecture-approval-report.md` records evidence, blockers, and PM approval.
- [ ] No application implementation or migration is included in this issue.

## Definition of Done

The architecture is considered ready for implementation only when the canonical documents are internally consistent, all P0 decisions have explicit outcomes, critical security invariants are testable, and the Project Manager has recorded approval.

## Out of Scope

- FastAPI endpoint implementation.
- SQLAlchemy models and Alembic migrations.
- React components.
- AI provider implementation.
- Background workers.
- Production deployment.

# Implementation Roadmap

**Owner:** Project Manager
**Architecture gate:** GitHub Issue #15
**Rule:** Do not start feature implementation until the relevant decisions are approved and canonical contracts are merged.

This roadmap is a dependency plan, not a claim that the listed GitHub issues already exist.

## Phase 0 — Architecture baseline

### A0.1 — Complete decision register
Maintain `docs/architecture/decision-register.md`. Resolve P0 decisions first.

### A0.2 — Consolidate security requirements
Maintain `docs/architecture/security-requirements.md` and map each security invariant to the API, domain, database, and tests.

### A0.3 — Reconcile canonical documents
Maintain `docs/architecture/product-requirements.md`, `database-design.md`, `domain-model.md`, `business-rules.md`, `api-contracts.md`, `architecture-decisions.md`, `security-requirements.md`, and `testing-strategy.md`. The legacy schema is archived under `docs/archive/architecture/`; do not maintain two competing schema sources.

### A0.4 — Architecture approval

Use the archived [documentation-validation-report.md](../archive/consolidation-2026-12-30/documentation-validation-report.md) as historical consolidation evidence only; it does not constitute current architecture approval.

Complete the current architecture review, update `decision-register.md`, and close Issue #15 only when all P0 decisions are resolved or explicitly accepted as blockers and all canonical documents agree.

## Phase 1 — Repository and backend foundation

### I1 — Verify project baseline and development commands
- Inspect actual backend/frontend package manifests, Python version, lockfiles, CI, Docker Compose, and test commands.
- Confirm current backend runtime status.
- Document reproducible local setup.
- Do not add a second package manager or lockfile.
- Determine whether `requirements.txt` is still required, redundant, or should be removed; document the decision and update repository references consistently.

### I2 — Establish FastAPI application foundation
- Application factory/entry point.
- Settings and environment validation.
- Structured error envelope and request ID.
- Health/readiness endpoints.
- Logging redaction.
- Unit tests.

### I3 — Establish PostgreSQL and Alembic
- Async SQLAlchemy engine/session lifecycle.
- Declarative base and naming conventions.
- Alembic configured against application metadata.
- PostgreSQL test service.
- Empty-database migration test.
- No production `create_all`.

**Dependencies:** I1.

## Phase 2 — Shared persistence and identity

### I4 — Implement core user and trip persistence
- User and Trip models.
- Normalized unique email.
- Password hash field.
- Role and active-state constraints.
- Trip ownership.
- Initial migration and PostgreSQL tests.

**Dependencies:** I3; D-001 and D-011 resolved.

### I5 — Implement authentication and refresh sessions
- Password hashing and verification.
- Login and current-user endpoint.
- JWT access-token verification.
- Refresh rotation, reuse detection, revocation.
- Rate limiting and generic errors.
- Authentication tests.

**Dependencies:** I4; D-010 approved.

### I6 — Implement shared authorization policies
- Current authenticated actor.
- Passenger ownership query policy.
- Current case-owner policy.
- Safe 404 behavior for passenger-owned resources.
- Authorization tests with multiple users.

**Dependencies:** I5 and case schema from I7.

## Phase 3 — Case and conversation vertical slice

### I7 — Implement case persistence and lifecycle
- Case model and approved fields.
- Case status/priority constraints.
- Trip/passenger relationship.
- Version column.
- State transition service.
- Create/list/detail API.
- PostgreSQL integration tests.

**Dependencies:** I4; D-001 and D-002 unresolved; D-018 approved (explicit transition table required before implementation).

### I8 — Implement case assignment history
- CaseAssignment model.
- One-open-assignment partial unique index.
- Claim and transfer services.
- Owner pointer consistency.
- Atomic event/idempotency writes.
- Independent-connection concurrency tests.

**Dependencies:** I7, I6, D-009 resolved.

### I9 — Implement messages and internal notes
- Message model and client message ID uniqueness.
- InternalNote model and support-only policy.
- Passenger and agent DTOs.
- Case event integration.
- Privacy sentinel tests.

**Dependencies:** I7, I6, D-012 resolved.

### I10 — Implement durable idempotency
- IdempotencyRecord model and constraints.
- Actor/operation/key scope.
- Request fingerprint.
- Stored response and replay authorization.
- Same-key/different-request conflict.
- Concurrent duplicate and restart tests.

**Dependencies:** I3, I4; D-016 resolved.

## Phase 4 — Found items and reservations

### I11 — Implement FoundItem and DriverReport
- Canonical item and report models.
- Unique normalized tracking code.
- Nullable report-to-item relationship.
- Restricted driver fields.
- Passenger-safe item DTO.
- PostgreSQL and privacy tests.


**Dependencies:** I3, I4.

### I12 — Implement report linking and physical identity reconciliation
- Explicit report-to-canonical-item linking.
- Identity review status and audit history.
- Define how duplicate FoundItem identities are prevented/reconciled.
- Reject ambiguous/merged/withdrawn items for reservation.
- All-or-nothing merge/link tests.

**Dependencies:** I11; D-004 resolved.

### I13 — Implement reservation lifecycle
- Reservation model and partial unique active-reservation index.
- Item row locking.
- Current case-owner and recipient validation.
- Specific reservation-ID cancellation.
- Item/reservation state consistency.
- PostgreSQL race tests.

**Dependencies:** I8, I11, I12, I10; D-003, D-005, D-006 unresolved; D-026 approved (confirmed match required when the matching workflow is active; explicit PM-approved product exception only).

## Phase 5 — AI and real-time behavior

### I14 — Implement AI provider boundary
- Injectable provider protocol.
- Deterministic fake provider.
- Server-side allow-listed context builder.
- Model-run lifecycle.
- Preserve passenger message on provider failure.
- Offline privacy and failure tests.

**Dependencies:** I9; D-013 resolved.

### I15 — Implement SSE and recovery semantics
- AI stream endpoint.
- Stable turn/message IDs.
- Terminal completed/failed/cancelled events.
- Reconnection cursor and ownership revalidation.
- Cancellation on human assignment.
- Tests for late chunks, disconnects, retries, and transfer.

**Dependencies:** I14, I8; D-014 approved (v1 SSE limited to AI turns with persisted event or message IDs).

## Phase 6 — Delivery and integration

### I16 — Implement atomic delivery
- Lock item and active reservation.
- Verify current owner and recipient.
- Update reservation, item, case, assignment.
- Insert event and one confirmation message.
- Persist idempotency result and minimal receipt.
- Receipt replay policy.
- Failure injection and response-loss retry tests.

**Dependencies:** I8, I9, I10, I13; D-007 approved (agent-recorded handoff; no proof in v1); D-008 unresolved.

### I17 — Implement notification outbox if required
- Only create this issue if product requirements demand durable notification delivery; D-015 approves no outbox in the first implementation slice otherwise.
- Outbox row in business transaction.
- Worker lease/retry.
- Unique event IDs and idempotent consumer.
- Crash/restart tests.

**Dependencies:** Durable-delivery product requirement; relevant event contracts stable (D-015 approved).

### I18 — End-to-end acceptance suite
- Passenger report to AI.
- Human claim and transfer.
- Driver report linking and item match.
- Reservation and cancellation.
- Atomic delivery.
- Cross-passenger and former-owner denial.
- Restart/retry and SSE reconnect.
- Run against PostgreSQL.

**Dependencies:** I1–I16; I17 if outbox selected.

## Execution rule

The team consists of five developers and one Project Manager. Each issue has one accountable developer and uses an isolated branch/worktree. Parallel implementation is allowed only for non-overlapping file scopes with an explicit integration plan coordinated by the Project Manager. Shared models, API contracts, lockfiles, and Alembic history require coordination before changes; do not create competing Alembic revisions. This follows `AGENTS.md`, `docs/development/ai-agent-policy.md`, and `docs/development/multi-agent-workflow.md`.

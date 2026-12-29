# Database Design

**Status:** Proposal for human review. PostgreSQL is the source of truth for workflow state and concurrency guarantees.

## SQLAlchemy Async model proposal

Use SQLAlchemy 2.x declarative mappings with `Mapped[...]`, `mapped_column`, `relationship`, PostgreSQL UUID, `JSONB`, and timezone-aware `DateTime`. Keep one `AsyncSession` per request/command and one transaction boundary per business operation. UUID primary keys use `gen_random_uuid()` or application-generated UUIDs; choose one convention consistently. Use explicit FK names and Alembic migrations. Avoid ORM cascades that silently erase audit or reservation history; prefer `RESTRICT`/`SET NULL` and explicit lifecycle actions.

Tables and columns are listed in [domain-model.md](domain-model.md). Map enums as PostgreSQL native enums only when values are stable and migrations are managed carefully; otherwise use `VARCHAR` plus `CHECK` constraints to make additive changes easier. Store money nowhere in the initial scope. Store time in UTC.

## Enum proposals

- `user_role`: `PASSENGER`, `SUPPORT_AGENT`
- `case_status`: `OPEN`, `WAITING_FOR_AGENT`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`
- `case_priority`: `NORMAL`, `HIGH`, `URGENT`
- `message_sender_type`: `PASSENGER`, `AGENT`, `AI`, `SYSTEM`
- `message_delivery_state`: `PENDING`, `COMPLETED`, `FAILED`, `CANCELLED`
- `found_item_status`: `AVAILABLE`, `RESERVED`, `DELIVERED`, `WITHDRAWN`
- `reservation_status`: `ACTIVE`, `CANCELLED`, `DELIVERED`, `EXPIRED`
- `case_event_type`: explicit set including `CASE_CREATED`, `ASSIGNED`, `TRANSFERRED`, `STATUS_CHANGED`, `RESERVATION_CREATED`, `RESERVATION_CANCELLED`, `DELIVERY_COMPLETED`, `MESSAGE_ADDED`, `DRIVER_REPORT_LINKED`.

`FoundItem.status` is denormalized for fast inventory filtering. It must be changed in the same transaction as the reservation; constraints/triggers should prevent contradictory states. Alternatively derive availability from reservation history, but that complicates locking and query performance.

## Constraints and indexes

- `users`: unique index on normalized `email`.
- `trips`: index `(passenger_id, departed_at DESC)`; passenger FK `ON DELETE RESTRICT`.
- `cases`: unique `case_number`; indexes `(passenger_id, updated_at DESC)`, `(status, priority, created_at)`, `(assigned_agent_id, status)`; FK to passenger and trip. Add `(id, passenger_id)` uniqueness if used to enforce same-owner composite trip FK.
- `case_assignments`: partial unique index on `case_id WHERE released_at IS NULL`; index `(agent_id, assigned_at DESC)`; unique idempotency key scoped by assignment command if stored here.
- `messages`: unique `(case_id, sender_user_id, client_message_id)` for user-authored messages where key is non-null; AI/system idempotency is handled by command key. Index `(case_id, created_at, id)` for stable chronological pagination.
- `internal_notes`: index `(case_id, created_at)`.
- `driver_reports`: unique normalized `tracking_code`; index `(found_item_id)` and `(reported_at DESC)`. Null `found_item_id` supports unmerged reports.
- `reservations`: partial unique index `UNIQUE(found_item_id) WHERE status = 'ACTIVE'`; indexes `(case_id, reserved_at DESC)` and `(found_item_id, status)`. Check that cancellation fields exist only for cancelled reservations and delivery fields exist only for delivered reservations.
- `found_items`: indexes `(status, category, found_at DESC)` and `(category, color)` as useful after query patterns are known.
- `case_events`: index `(case_id, occurred_at, id)`; no updates/deletes from normal app role.
- `chat_summaries`: index `(case_id, created_at DESC)`; unique `(case_id, through_message_id, status)` only if product confirms one summary per conversation boundary.
- `idempotency_records`: unique `(scope, actor_user_id, key)` (including a stable representation for system actors); index on `expires_at` for cleanup. Persist request hash and original response so key reuse with different input returns `409`.

Use `NOT NULL`, `CHECK`, and foreign-key constraints for invariants that fit the row. Avoid storing private notes in general-purpose JSON event payloads.

## Transactions and locking

- **Create case + initial message + event:** one transaction. Commit the passenger's request before calling AI; external AI work is outside the transaction.
- **Message submission:** insert with unique client key; on duplicate return the existing row/result. Never hold a DB transaction open during streaming.
- **Claim/transfer case:** conditional update or lock the case row and assignment row, close any current assignment, insert the new assignment, update current owner, append event, and store idempotency result in one transaction. A partial unique index is the final race guard.
- **Reserve item:** transaction locks the FoundItem (`SELECT ... FOR UPDATE`) and verifies item is reservable, case is eligible, agent owns case, and recipient is fixed. Insert ACTIVE reservation, update item status, append event, and store idempotency response. Partial unique index remains mandatory even with locks.
- **Cancel reservation:** lock item and active reservation; require reason; transition reservation and item together; append event. Repeated same-key request returns the stored result. A distinct cancellation against an already inactive reservation returns a stable conflict/current state.
- **Merge driver reports:** lock canonical item and reports in deterministic ID order; verify all reports are unlinked or already linked to this same item; link them and append audit events together. Different-item merge returns conflict and makes no changes.
- **Delivery:** one transaction locks item and reservation, verifies ownership and state, marks both delivered, closes case, writes case event and system chat confirmation, and records idempotent result. No external network call occurs inside it. Any failure before commit rolls all changes back.

Use `READ COMMITTED` plus explicit row locks and uniqueness constraints for the above single-item/single-case invariants. Retry serialization/deadlock failures only for safe idempotent commands, with bounded backoff. Do not blindly retry arbitrary transactions. Keep external effects (SSE, AI, notifications) after commit or use a transactional outbox if guaranteed delivery is required.

## Migration and operations notes

Alembic revisions are the only schema change path. Native enum additions require explicit migration ordering and deployment compatibility planning. Keep migrations additive where possible, backfill before adding `NOT NULL`, and do not use `create_all` in production. Indexes on large tables may need concurrent creation in operational migrations. Retention/erasure policy for messages, notes, events, and idempotency records is unresolved.

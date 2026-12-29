# Testing Strategy

AI tests must run with no API key, network access, or live provider. Inject an `AIProvider` protocol and use deterministic fake implementations in tests; fail fast if a test attempts an unmocked external call. Do not make test results depend on model wording.

## Unit tests

- Pydantic request validation, normalization, and response privacy filtering.
- Case state transition table and role/object permission policy, including wrong passenger and former agent.
- Idempotency behavior: same key/same body replay; same key/different body conflict; scope isolation across actors and operations.
- Message lifecycle: pending/completed/failed/cancelled and no partial AI completion.
- Reservation eligibility, cancellation reason validation, merge conflict rules, and delivery preconditions.
- AI orchestration with fake success, timeout, provider error, cancellation, and malformed stream event. Verify original passenger message persists and prompt context excludes notes and private driver data.
- Cursor pagination ordering and stable serialization of event payloads.

Unit tests use repository/service fakes for decisions and do not claim to validate database race guarantees.

## Integration tests

Run against PostgreSQL (prefer a disposable container/database matching production major version), migrations applied from a clean schema. SQLite is useful for fast non-concurrency tests but cannot validate PostgreSQL partial indexes, locking, or transaction behavior.

- CRUD and FK behavior for users, trips, cases, messages, reports, items, reservations, events, notes, and summaries.
- Passenger object-level access returns 404 and never exposes another passenger's fields.
- Case creation + initial message + event commit together; database failure rolls back all three.
- Unique driver tracking code and all-or-nothing report merge.
- Partial unique active-reservation constraint rejects a second active reservation even when inserting directly.
- Cancellation state/reason, item availability, and event update commit/rollback together.
- Delivery success updates reservation, item, case, event, confirmation message, and idempotency row; injected failure at each write leaves all unchanged.
- AI failure after request persistence returns service-unavailable/failed turn while preserving passenger case and message.
- API contract serialization excludes internal notes and driver private fields; OpenAPI schema snapshots are reviewed when changed.

## Concurrency tests

Use real independent PostgreSQL connections and synchronized barriers, not mocked repositories. Repeat race tests enough times to expose timing assumptions.

- Many agents claim one case: exactly one current assignment, one success, remaining stable conflicts; no duplicate assignment events from retries.
- Two agents reserve one item for different cases: exactly one active reservation and item state `RESERVED`; loser gets conflict.
- Two identical idempotent reservation requests: one business row/result, both callers resolve to same result.
- Concurrent cancellation and delivery: only one legal terminal transition; state and history agree.
- Concurrent driver-report merges to different items: a report links to no more than one item; a losing merge makes no partial changes.
- Message retries across concurrent requests: one row for each client message key.
- Transfer racing with an agent mutation: only the current owner at commit can perform the mutation, based on lock/conditional update semantics.

## Failure and retry tests

- Simulate connection loss before commit and verify rollback; simulate response loss after commit and verify idempotent replay.
- Inject deadlock/serialization failure and verify only safe idempotent commands retry with bounded attempts.
- Fail AI DNS/connect/read midstream; verify no completed partial assistant response, original report remains, and client receives a terminal stream event.
- Fail SSE client midstream; verify server task cancellation policy and persisted message state are deterministic.
- Fail notification/outbox delivery after DB commit; verify row remains retryable and consumer deduplicates by event ID (if outbox selected).
- Restart application between request and retry; idempotency behavior must be database-backed, not process memory.
- Expiry worker duplicate execution and crash between selection and update; only transactional transitions release items.

## Test environments and gates

- Fast CI lane: unit tests plus API tests against local PostgreSQL service; no network egress and no AI credentials.
- Migration lane: upgrade from empty schema and supported prior revision, then downgrade only where downgrade is intentionally supported.
- Race lane: PostgreSQL concurrency suite, isolated schema/database per job.
- Use deterministic clock injection and fixed UUIDs where useful. Assert both HTTP outcome and final persisted state. Keep test secrets synthetic. No real passenger or driver data.

## Acceptance criteria for the hard guarantees

The suite must prove: max one active reservation per physical item; max one current case owner; identical retries do not duplicate effects; delivery changes are all-or-nothing; cross-passenger reads disclose no data; and AI test suite completes offline with credentials removed.

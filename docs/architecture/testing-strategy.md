# Testing Strategy

**Status:** Canonical testing baseline
**Authority:** This document defines required test layers and gates. Business invariants are defined in [business-rules.md](business-rules.md); security requirements are defined in [security-requirements.md](security-requirements.md).

AI tests must run with no API key, network access, or live provider. Inject an `AIProvider` protocol and use deterministic fake implementations. Fail fast if a test attempts an unmocked external call. Do not make test results depend on model wording.

## 1. Unit tests

- Pydantic request validation, normalization, and response privacy filtering.
- Deterministic email normalization tests for trim/case/NFC/IDNA mapping, rejected malformed inputs, control characters, embedded whitespace, empty/hyphen-edge labels, Unicode local-part rejection, and length bounds (D-011).
- Vocabulary validation tests for all D-022 role/status/type values and archived-alias rejection in active schemas and DTOs.
- Case state transition table and role/object permission policy, including wrong passenger and former agent.
- Idempotency behavior: same key/same body replay; same key/different body conflict; scope isolation across actors and operations.
- Message lifecycle: `PENDING`, `COMPLETED`, `FAILED`, and `CANCELLED`; no partial AI completion.
- Reservation eligibility, cancellation reason validation, match rules (under D-026, a confirmed match is required when the matching workflow is active; explicit PM-approved product exception only), and delivery preconditions.
- AI orchestration with fake success, timeout, provider error, cancellation, and malformed stream event. Verify the original passenger message persists and prompt context excludes notes, driver-private data, and other passengers' data.
- Cursor pagination ordering and stable serialization of event payloads.
- Stale-version handling and out-of-order response reconciliation.

Unit tests use repository/service fakes for decisions and do not claim to validate database race guarantees.

## 2. Integration tests

Run against PostgreSQL (prefer a disposable container or database matching the production major version), with migrations applied from a clean schema. SQLite is useful for fast non-concurrency tests but cannot validate PostgreSQL partial indexes, locking, or transaction behavior.

- CRUD and FK behavior for users, vehicles, trips, categories, cases, assignments, messages, notes, reports, items, matches, reservations, events, model runs, summaries, and idempotency records.
- Normalized-email uniqueness in PostgreSQL: inputs differing only by trim, case, NFC, or IDNA mapping cannot create two accounts; concurrent duplicate inserts yield one success and a constraint failure for the loser.
- Out-of-vocabulary role, status, priority, sender-type, delivery-state, actor-type, and event-type values are rejected by PostgreSQL `CHECK` constraints for every D-022 vocabulary column.
- Passenger object-level access returns `404` and never exposes another passenger's fields.
- Case creation, initial message, and event commit together; database failure rolls back all three.
- Unique driver tracking code and all-or-nothing report linking or merge.
- Partial unique active-reservation constraint rejects a second active or delivered reservation for one item even when inserting directly.
- Composite foreign keys bind cases to passenger trips and reservations to the case passenger.
- Cancellation state, reason, event, and idempotency update commit or roll back together.
- Delivery success updates reservation, item, case, assignment, event, confirmation message, and idempotency row; injected failure at each write leaves all unchanged.
- AI failure after request persistence returns service-unavailable or failed turn while preserving the passenger case and message.
- API contract serialization excludes internal notes and driver-private fields; OpenAPI schema snapshots are reviewed when changed.
- Model-run and summary publication rules reject stale or mismatched source versions.

## 3. Concurrency tests

Use real independent PostgreSQL connections and synchronized barriers, not mocked repositories. Repeat race tests enough times to expose timing assumptions.

- Many agents claim one case: exactly one current assignment, one success, remaining stable conflicts, and no duplicate assignment events from retries.
- Two agents reserve one item for different cases: exactly one active reservation and the loser receives a conflict.
- Two cases compete through two driver reports linked to one canonical item: exactly one reservation succeeds and both tracking codes resolve to the same item state.
- Two identical idempotent reservation requests: one business row and result; both callers resolve to the same result.
- Concurrent cancellation and delivery: only one legal terminal transition; state and history agree.
- Concurrent driver-report links to different items: a report links to no more than one item; a losing batch makes no partial changes.
- Message retries across concurrent requests: one row for each client message key.
- Transfer racing with an agent mutation: only the current owner at commit can perform the mutation.
- Stale-version writes: two mutations with the same expected version produce one success and one `409` or `412`.

## 4. Failure, retry, and restart tests

- Simulate connection loss before commit and verify rollback; simulate response loss after commit and verify idempotent replay.
- Inject deadlock or serialization failure and verify only safe idempotent commands retry with bounded attempts.
- Fail AI DNS, connect, or read midstream; verify no completed partial assistant response, original report remains, and client receives a terminal stream event.
- Fail SSE client midstream; verify server task cancellation policy and persisted message state are deterministic.
- Restart the application between request and retry; idempotency behavior must be database-backed, not process memory.
- Restart during an AI run; verify the run has a deterministic terminal or recoverable state and never appears completed with partial output.
- Fail notification delivery after database commit; D-015 approves no transactional outbox in the first implementation slice unless product requirements demand durable notification delivery. If durable delivery is later required, verify the outbox row remains retryable and consumers deduplicate by event ID.
- If D-005 approves reservation expiry, test duplicate expiry-worker execution and crash between selection and update; only a transactional transition may release an item.

## 5. Privacy and AI tests

- Insert unique sentinels into internal notes, driver-private fields, source references, and private markers. Assert the values never appear in passenger APIs, public events, replay bodies, AI prompts, summaries, SSE payloads, or logs.
- Use a deterministic fake provider that records the exact prompt. Verify it contains only allow-listed context for one authorized case.
- Test cross-case AI requests, timeout, provider error, malformed stream, cancellation, ownership transfer during streaming, and offline operation without API credentials.
- Verify passenger messages survive AI failure and that incomplete output is not marked `COMPLETED`.

## 6. Stale frontend tests

- Simulate an older case response arriving after a newer response; the client must not overwrite the newer version.
- Simulate an older SSE event arriving after a newer event; the client must ignore or reconcile it using event IDs and versions.
- Submit a stale owner mutation after transfer; the backend must reject it and the client must refresh authoritative state.
- Submit a stale reservation or delivery mutation with an old expected version; the backend must return `409` or `412`.
- Preserve unsent drafts when a request fails or ownership changes.

## 7. Test environments and gates

- Fast CI lane: unit tests plus API tests against local PostgreSQL; no network egress and no AI credentials.
- Migration lane: upgrade from empty schema and supported prior revision, then downgrade only where downgrade is intentionally supported.
- Race lane: PostgreSQL concurrency suite, isolated schema or database per job.
- Use deterministic clock injection and fixed UUIDs where useful. Assert both HTTP outcome and final persisted state. Keep test secrets synthetic. No real passenger or driver data.
- CI must not silently skip PostgreSQL-specific tests. If the database service is unavailable, the gate fails rather than reporting success.

## 8. Acceptance criteria for the hard guarantees

The suite must prove:

- Max one active reservation per physical item.
- Max one current case owner.
- Identical retries do not duplicate effects.
- Delivery changes are all-or-nothing.
- Cross-passenger reads disclose no data.
- Internal notes and driver-private data never reach passenger or AI paths.
- Concurrent assignment and reservation races have one deterministic winner.
- Restart recovery does not duplicate work or mark partial AI output complete.
- Stale frontend responses and stale writes cannot overwrite newer server state.
- AI tests complete offline with credentials removed.
- Authentication email normalization is deterministic, duplicate canonical identities are rejected by PostgreSQL, and malformed/unknown/wrong-password/disabled login responses are indistinguishable.
- Every D-022 vocabulary-backed column rejects out-of-vocabulary values at the database layer.

## 7. Gate separation

Tests in this document are **implementation conformance gates**: they are required before claiming an implementation complete or merging feature work, but they are not substitutes for decision approval, required human review evidence, or independent human Pull Request review. Conversely, an `APPROVED` decision does not by itself prove that implementation tests pass. D-011 and D-022 acceptance criteria in [decision-register.md](decision-register.md) separate Decision Approval and Human Review Evidence from Implementation Conformance and Integration/Delivery for this reason.

# Backend Security and Reliability Requirements

**Status:** Canonical security requirements baseline
**Sources:** Backend Security Review dated 2026-12-30; Issue #11 database review; Issue #14 cross-architecture review
**Scope:** Requirements for future implementation. This document records confirmed design and documentation gaps; it does not claim that runtime vulnerabilities were reproduced.

## 1. Security model

The backend is authoritative for identity, authorization, resource ownership, workflow state, and privacy. Frontend checks are presentation safeguards only.

Every protected operation derives the actor from the authenticated server-side identity. Client-supplied passenger IDs, agent IDs, roles, or ownership claims are not authorization evidence.

## 2. Security issue register

The following issues are design gaps found in the repository and its review evidence. Each entry states the required protection at the database, API, and test layers.

### 2.1 JWT authentication

- **Failure scenario:** A forged, expired, wrong-algorithm, wrong-issuer, or revoked token is accepted; a disabled account continues to act; a stale token retains a role after the user's role changes; or differently formatted email inputs create duplicate or ambiguous identities.
- **Root cause:** Authentication is documented as JWT-based and the refresh scheme is approved in D-010, but token validation, refresh rotation, revocation, active-account checks, and deterministic identifier normalization are not implemented or fully specified.
- **Required protection:** Validate signature, allowed algorithm, issuer, audience, expiry, not-before, and issued-at claims. Use short-lived access tokens. Load the current user and verify `is_active` and current role on every request. Implement the refresh scheme approved in D-010 (short-lived signed access JWT plus opaque random refresh token stored hashed server-side, rotated on use, with reuse detection and revocation; Secure, HttpOnly, SameSite cookie if deployment and browser model support it). Apply the single deterministic email-normalization rule proposed in D-011 (octet-based limits, IDNA2008/UTS #46 non-transitional, shared application normalizer) before storage, uniqueness checks, and login lookup. Hash passwords with Argon2id or bcrypt using a maintained implementation. Rate-limit login and refresh. Never log credentials or tokens. Treat email as personal data and do not expose or log it beyond authorized DTOs and operational need.
- **Database-level protection:** Store only canonical normalized email in `users.email` with a PostgreSQL unique constraint; reject non-lowercase stored forms. Store only password hashes. Store hashed refresh token identifiers, rotation state, expiry, and revocation state; never store raw refresh tokens.
- **API-level protection:** Require bearer authentication on protected routes. Registration/account-update endpoints may return normal validation errors for malformed input without exposing DB internals or other accounts' data. Login is different: after login processing begins, malformed/unnormalizable email, unknown email, wrong password, and disabled account return the same generic `401` with the same message shape (no account-existence signal). Request-shape validation before credential authentication (malformed JSON/wrong field types) may return `400` but must not perform account lookup or disclose account state. Do not trust roles or user IDs from request bodies. Reject disabled accounts. Do not add a `username` login path without an approved successor decision.
- **Automated test:** Cover valid login, invalid password, disabled user, malformed identifier, normalization collision attempts, expired token, wrong algorithm, wrong issuer/audience, revoked refresh token, refresh replay, role change after token issuance, password-hash storage, rate limits, and absence of credentials, tokens, and unnecessary email PII from logs. Also verify login returns the same generic `401` for malformed/unknown/wrong-password/disabled-account cases and that pre-auth request-shape `400` does not leak account state.

### 2.2 Passenger object-level authorization

- **Failure scenario:** A passenger reads or mutates another passenger's trip, case, message, event, reservation, or receipt by changing a UUID or supplying another passenger ID.
- **Root cause:** Role checks alone do not scope object queries; ownership must be enforced in every service and query path.
- **Required protection:** Scope every passenger-owned query by the authenticated `passenger_id`. Apply the policy to trips, cases, messages, events, reservations, receipts, and streams. Return `404` where existence is sensitive. Use composite foreign keys where appropriate.
- **Database-level protection:** Bind `cases(trip_id, passenger_id)` to `trips(id, passenger_id)` and `reservations(case_id, recipient_user_id)` to `cases(id, passenger_id)`. Use restrictive foreign keys so ownership cannot be reassigned silently.
- **API-level protection:** Never accept a passenger ID from the client as authority. Enforce ownership in service/query layers. Passenger DTOs exclude internal fields. Return `404` for cross-passenger access.
- **Automated test:** Create two passengers with unique sentinel data. Attempt cross-passenger reads and writes for every resource type. Assert `404`, no state change, and no sentinel leakage. Repeat for SSE and replay endpoints.

### 2.3 Agent ownership validation

- **Failure scenario:** A support agent who no longer owns a case, or who never owned it, sends a message, writes a note, reserves an item, cancels a reservation, or records delivery. A stale browser view shows the former owner as current.
- **Root cause:** A support role check is not sufficient; owner-only operations must validate the current open assignment under the same transaction that commits the mutation.
- **Required protection:** Require the support role and the current open `case_assignments` row. Recheck ownership under a row lock or compare-and-set transaction before contested writes. Transfer must atomically end the prior assignment, open the new assignment, update `assigned_agent_id`, append an event, and store the idempotency result. Former owners lose restricted access immediately.
- **Database-level protection:** Partial unique index on `case_assignments(case_id) WHERE ended_at IS NULL`. Deferred consistency check that `cases.assigned_agent_id` equals the open assignment and is null outside `IN_PROGRESS`. Closed assignment periods are immutable.
- **API-level protection:** Owner-only endpoints check current assignment, not role alone. Claim is atomic and returns `409 CASE_ALREADY_CLAIMED` to losers. Transfer is atomic and validates the target agent. Queue and claim are the only support exceptions that do not require prior ownership.
- **Automated test:** Use independent PostgreSQL connections to race claim and transfer against messages, notes, reservations, cancellation, and delivery. Assert one winner, one open assignment, matching owner pointer, no duplicate events, and rejection of the former owner after commit.

### 2.4 Internal note privacy

- **Failure scenario:** An internal note appears in a passenger API response, public event, SSE payload, idempotency replay body, log, summary, or AI prompt.
- **Root cause:** Notes are stored in the same general conversation or event payloads, or response serializers and AI context builders do not enforce an allow-list.
- **Required protection:** Store notes separately from messages. Provide no passenger-facing note endpoint. Restrict note reads and writes to the approved support policy. Never include note bodies in public DTOs, SSE events, idempotency response bodies, logs, summaries, or AI context.
- **Database-level protection:** Separate `internal_notes` table with `case_id` and `author_agent_id`. Do not place note bodies in general `case_events.metadata` or `idempotency_records.response_body`. Restrict application-role access to support-only queries.
- **API-level protection:** Support-only endpoints require the current owner. Passenger schemas have no note field. Event and replay DTOs use allow-listed fields. AI context builder excludes `internal_notes` by construction.
- **Automated test:** Insert a unique sentinel into an internal note. Assert it never appears in passenger case/message/event/replay responses, AI prompts, summaries, SSE payloads, or logs. Test both owner and non-owner support access.

### 2.5 Driver private information

- **Failure scenario:** Driver identity, contact details, source references, private markers, or private report notes reach a passenger, an AI prompt, a public event, or an idempotency replay body.
- **Root cause:** Driver reports are modeled as a single unrestricted record, or passenger and AI serializers expose all report fields.
- **Required protection:** Treat driver identity/contact details, source references, private markers, and private report data as restricted. Passenger responses expose only allow-listed item fields and permitted report counts. AI context receives no driver-private data. Avoid placing private fields in general event JSON. Restrict support access to fields required for the workflow.
- **Database-level protection:** Keep private fields in restricted columns on `driver_reports` (baseline: `private_marker`, `source_reference`; future contact fields require explicit privacy policy). Do not copy them into `found_items`, public `case_events`, `item_events.metadata`, or `idempotency_records.response_body`.
- **API-level protection:** Use separate passenger, support, and receipt DTOs. Never serialize ORM entities directly. Public event payloads use allow-listed fields and a versioned schema.
- **Automated test:** Insert unique sentinels into driver-private fields. Assert they do not appear in passenger case/message/event/replay responses, AI prompts, summaries, SSE payloads, or logs. Verify support DTOs expose only approved fields.

### 2.6 AI prompt data isolation

- **Failure scenario:** The AI provider receives internal notes, driver-private data, another passenger's case, unrelated cases, secrets, or non-public events. A late model result overrides a human decision.
- **Root cause:** Context is assembled from broad database queries or raw serializers instead of an explicit per-case allow-list; provider calls are not isolated from authorization and transaction state.
- **Required protection:** Authorize the case before building context. Build context server-side for exactly one case from an explicit allow-list of passenger-visible messages and approved case metadata. Exclude internal notes, driver-private fields, other passengers' data, unrelated cases, credentials, and non-public events. Treat model output as untrusted. Persist the passenger message before invoking the provider. Do not hold a database transaction open while calling or streaming. Do not mark partial output as completed. Default to minimal model-run metadata; see D-013.
- **Database-level protection:** `model_runs` records durable execution state, source version, generation, and request key. `chat_summaries` records review status and source version. Raw prompt retention is not enabled by default. Case and message queries are scoped by `case_id` and passenger ownership.
- **API-level protection:** The provider adapter receives a typed, allow-listed context object. SSE events carry only approved fields. A successful human claim or assignment cancels or stops an incompatible AI turn. AI failures preserve the passenger message.
- **Automated test:** Use a deterministic fake provider that records the exact prompt. Verify all prohibited sentinels are absent. Test timeout, provider error, malformed stream, cancellation, ownership transfer during streaming, cross-case requests, and offline operation without API credentials.

### 2.7 Concurrent case assignment

- **Failure scenario:** Two agents claim the same case simultaneously, both receive success, or the case ends with two open assignments or an owner pointer that disagrees with assignment history.
- **Root cause:** Application pre-checks without a database uniqueness constraint and transaction lock allow a race window.
- **Required protection:** Claim and transfer must be transactional. Use a partial unique index on open assignments and row locks or compare-and-set updates. Recheck eligibility and current owner before commit. Append exactly one event per successful transition.
- **Database-level protection:** `UNIQUE(case_id) WHERE ended_at IS NULL` on `case_assignments`. Deferred consistency check between `cases.assigned_agent_id` and the one open assignment. Closed assignment periods immutable.
- **API-level protection:** Claim returns `409 CASE_ALREADY_CLAIMED` to losers. Transfer validates current owner and target agent. Idempotent retries return the original result after reauthorization.
- **Automated test:** Run many synchronized claims against one case using independent PostgreSQL connections. Assert exactly one success, one open assignment, one owner pointer, one event, and stable conflicts for losers. Race transfer against a former owner's mutation.

### 2.8 Concurrent reservations

- **Failure scenario:** Two agents reserve the same physical item for different cases, or an item is reserved after delivery, merge, withdrawal, or identity review.
- **Root cause:** Availability is checked outside the write transaction, or uniqueness is enforced only on one item ID without checking physical identity and eligibility.
- **Required protection:** Lock the canonical item row and check item eligibility, current case ownership, recipient, and optional match. Insert the active reservation and record the event in one transaction. Enforce uniqueness in PostgreSQL. Treat physical identity reconciliation separately; a unique index on `found_item_id` cannot prevent two different IDs from representing the same real-world object.
- **Database-level protection:** Partial unique index `UNIQUE(found_item_id) WHERE status IN ('ACTIVE', 'DELIVERED')`. Composite FK binding recipient to case passenger. Composite FK for an optional match. Check constraints for legal reservation states and terminal fields. Eligibility checks for `merged_into_id`, `withdrawn_at`, and `review_required`.
- **API-level protection:** Reservation endpoint requires current ownership, eligible item, and non-empty `reserve_reason`. Competing requests return `409 ITEM_UNAVAILABLE`. Same-key retries return the original reservation. Cancellation targets a specific `reservation_id`.
- **Automated test:** Use independent PostgreSQL connections and barriers. Race two reservations for one item, two cases through two reports linked to one root, cancellation against delivery, and a delayed retry after re-reservation. Assert exactly one active reservation, one winner, no partial changes, and no effect on a newer reservation.

### 2.9 Idempotency

- **Failure scenario:** A retried create, claim, transfer, reservation, cancellation, message, merge, or delivery duplicates a business row, event, or confirmation. A key reused with different input returns the original unrelated result. A retry after restart loses deduplication state.
- **Root cause:** Deduplication is in memory, scoped too broadly, or committed separately from the business change.
- **Required protection:** Persist actor, operation, key, normalized request hash, response status/body, and completion state in `idempotency_records` in the same transaction as the business change. Scope by authenticated actor and operation. Same key plus same request returns the original result. Same key plus different request returns `409 IDEMPOTENCY_KEY_REUSED`. Reauthorize before replay. Retain durable delivery protection beyond short response retention.
- **Database-level protection:** Unique `(actor_user_id, operation, request_key)`. Store request hash and immutable response snapshot. Use `client_message_id` uniqueness for human messages. Delivery has a durable unique `delivery_operation_id`.
- **API-level protection:** Require `Idempotency-Key` for retryable commands. Require `client_message_id` for human messages. Reauthorize replay requests. Never include internal notes or driver-private content in replay bodies.
- **Automated test:** Test same key/same body replay, same key/different body conflict, scope isolation across actors and operations, concurrent duplicate requests, response loss after commit, and retry after application restart. Assert both HTTP result and persisted rows.

### 2.10 Atomic delivery

- **Failure scenario:** Delivery marks the reservation delivered but fails to close the case, end the assignment, clear the owner, append the event, insert the confirmation, or store the receipt. A response loss creates a second confirmation. A failure leaves a closed case with an active hold.
- **Root cause:** Delivery writes are committed independently, external calls occur inside the transaction, or retry logic does not use a durable delivery operation reference.
- **Required protection:** One transaction locks item and active reservation, verifies current owner and recipient, transitions the reservation to `DELIVERED`, closes the case, ends the assignment, clears `assigned_agent_id`, appends an event, inserts exactly one system confirmation, and stores the idempotency result and minimal receipt. No external network call occurs inside the transaction. A failure before commit rolls back all writes. Response-loss retry returns the prior result without a second confirmation. Receipt access after ownership changes follows D-008.
- **Database-level protection:** Terminal reservation fields are mutually exclusive and immutable. Unique `delivery_operation_id`. Unique delivery confirmation/event correlation where implemented. Composite FKs bind the recipient and match. Parent deletion cannot cascade away delivery history.
- **API-level protection:** Delivery endpoint requires current ownership and legal state. Returns a minimal receipt. Stale version returns `409` or `412`. SSE/push updates are emitted after commit.
- **Automated test:** Inject a failure after each delivery write and assert complete rollback. Simulate response loss after commit, restart, and retry; assert one delivery, one confirmation, one receipt, and no duplicate event. Race transfer against delivery and cancel against delivery.

### 2.11 Server restart and recovery

- **Failure scenario:** An AI turn, background worker, or retryable command is interrupted by process restart and is left permanently running, duplicated, or marked complete with partial output. In-memory idempotency state is lost.
- **Root cause:** Workflow state or deduplication lives in process memory, workers lack leases, or startup recovery is undefined.
- **Required protection:** PostgreSQL is the source of truth. Model runs and background work use durable states. Workers use leases or claim tokens where concurrent execution is possible and are idempotent. Interrupted AI turns must not appear completed. Idempotency state survives restart. Startup recovery behavior is deterministic and tested.
- **Database-level protection:** Durable `model_runs` states (`QUEUED`, `RUNNING`, `COMPLETED`, `STOPPED`, `FAILED`), `idempotency_records`, and append-only events. Lease/claim fields where background workers are introduced. No process-local deduplication as the only guard.
- **API-level protection:** A restarted process re-reads durable state before serving retries or streams. AI stream reconnect uses persisted message and run identifiers. A failed or stopped run returns a terminal event and never a completed partial message.
- **Automated test:** Restart the application between request and retry. Restart during an AI stream. Restart a worker between claim and completion. Assert deterministic recovery, no duplicate business effect, no false completion, and preserved passenger messages.

### 2.12 Stale frontend responses

- **Failure scenario:** An older response or SSE event overwrites newer case ownership, reservation, or delivery state in the browser. A stale page submits a write after transfer or after another agent reserved the item.
- **Root cause:** The API does not expose or enforce resource versions, clients apply responses out of order, or the backend trusts the ownership state displayed by the client.
- **Required protection:** Backend state is authoritative. Use monotonic resource versions or ETags for contested mutations. Require expected version or `If-Match` where stale state could cause incorrect ownership, reservation, cancellation, or delivery. Return a safe `409` or `412`. SSE events need stable IDs and ordering/version semantics if replay is supported. Clients ignore older responses/events and reconcile after reconnect.
- **Database-level protection:** Monotonic `version` on `cases` and `found_items`; version increments in the same transaction as contested writes. Conditional updates or row locks ensure the version check is atomic with the mutation.
- **API-level protection:** Include `version` in resource responses. Accept `expected_version` or `If-Match` for contested mutations. Recheck current ownership and state at commit. Never accept client-supplied ownership as authorization.
- **Automated test:** Submit two concurrent mutations with the same expected version; assert one succeeds and one returns `409` or `412`. Simulate out-of-order frontend responses and SSE events; assert the client keeps the newer version. Test transfer followed by a stale former-owner write.

## 3. Authentication

- Validate JWT signature and an explicit allowed algorithm.
- Validate issuer, audience, expiry, not-before, and issued-at claims.
- Use short-lived signed access tokens and the refresh scheme approved in D-010.
- Store only hashed refresh token identifiers, rotate on use, detect reuse, and support revocation.
- Load the current user and verify the account is active and the current role.
- Normalize authentication email with the single D-011 rule before storage, uniqueness checks, and login lookup; PostgreSQL uniqueness is authoritative.
- Hash passwords with Argon2id or bcrypt using a maintained implementation.
- Rate-limit login and refresh endpoints.
- Return generic authentication errors for malformed, unknown, wrong-password, and disabled-account attempts.
- Never log passwords, access tokens, refresh tokens, authorization headers, or unnecessary email PII.

## 4. Object-level authorization

### Passenger policy

- Scope every passenger-owned query by authenticated `passenger_id`.
- Apply the policy to trips, cases, messages, events, reservations, receipts, and streams.
- Return `404` for inaccessible passenger-owned resources where existence is sensitive.
- Enforce ownership in service/query layers, not only router role checks.
- Use composite foreign keys where appropriate to bind a case to its passenger's trip and a reservation to the case passenger.

### Support policy

- Require the support role and current open assignment for owner-only operations.
- Apply the policy to case detail, messages, internal notes, matches, reservations, cancellation, delivery, and agent SSE access.
- Recheck current ownership under a row lock or equivalent compare-and-set transaction before committing contested writes.
- After transfer, the former owner loses restricted access.
- Claim and transfer update assignment history, current owner, event history, and idempotency state atomically.

## 5. Privacy boundaries

- Use separate explicit DTOs for passenger, support, and receipt contexts.
- Never serialize ORM entities directly as public API responses.
- Public event payloads use allow-listed fields and a versioned schema.
- Internal notes are stored separately and excluded from passenger and AI paths.
- Driver-private fields are restricted and excluded from passenger and AI paths.
- Do not place private fields in general event JSON, logs, summaries, or idempotency replay bodies.

## 6. AI context isolation

- Authorize the case before building AI context.
- Build context server-side for exactly one case.
- Use an explicit allow-list of passenger-visible messages and approved case metadata.
- Exclude internal notes, driver-private fields, other passengers' data, unrelated cases, credentials, and non-public events.
- Treat model output as untrusted input.
- Persist the passenger's message before invoking the provider.
- Keep the provider behind an injectable interface.
- Do not hold a database transaction open while calling or streaming from the provider.
- Define cancellation and ownership-transfer behavior for active AI turns.
- Do not mark partial output as a completed assistant message.
- Default to not retaining raw prompt content; persist minimal model-run metadata unless D-013 permits more.

## 7. Idempotency and replay

- Persist actor, operation scope, key, normalized request fingerprint, response status/body, and expiry in PostgreSQL.
- Store the idempotency row in the same transaction as the business operation.
- Same key plus same request returns the original result.
- Same key plus different request returns `409 IDEMPOTENCY_KEY_REUSED`.
- Scope keys by authenticated actor and operation.
- Reauthorize access before replaying stored results.
- Do not store private notes or driver-private content in replay payloads.
- Delivery needs durable business-level duplicate protection, not only a short-lived cache entry.
- Retention duration remains open in D-016.

## 8. Concurrency and transactional integrity

- Use PostgreSQL partial unique indexes, foreign keys, checks, row locks, and explicit transactions.
- Acquire locks in a consistent order to reduce deadlocks.
- Retry transient serialization or deadlock failures only for safe idempotent commands, with bounded backoff.
- Do not hold a database transaction open during AI calls or streaming.
- Emit external updates after commit; under D-015, no transactional outbox is added in the first implementation slice unless product requirements demand durable notification delivery.

## 9. Server restart and recovery

- PostgreSQL is the source of truth for workflow state.
- Model runs and background work use durable states.
- Workers use leases or claim tokens where concurrent execution is possible.
- Interrupted AI turns must not appear completed.
- Idempotency state must survive process restarts.
- Startup recovery behavior must be deterministic and tested.

## 10. Stale clients and event ordering

- Backend state is authoritative.
- Use monotonic resource versions or ETags for contested mutations.
- Require expected version or `If-Match` where stale state could cause incorrect ownership, reservation, cancellation, or delivery.
- Return a safe `409` or `412` response for stale writes.
- SSE events need stable IDs and ordering/version semantics if replay is supported.
- Clients ignore older responses/events and reconcile after reconnect.

## 11. Logging and operational safeguards

- Never log passwords, tokens, secrets, internal-note bodies, driver-private data, or raw prompts.
- Use request IDs and safe error codes.
- Keep test data synthetic.
- Use a disposable PostgreSQL database for integration and failure tests.
- Do not run destructive database commands against shared or production environments.

## 12. Minimum security test matrix

| Area | Required proof |
|---|---|
| Authentication | Invalid, expired, revoked, wrong-algorithm, wrong-issuer, disabled-user, and malformed-identifier cases are rejected; normalization collisions cannot create duplicate identities |
| Passenger authorization | Cross-passenger resource access returns `404` without data leakage |
| Agent authorization | Former owner and non-owner agent cannot perform restricted operations |
| Internal notes | Sentinel never reaches passenger APIs, AI, events, replay bodies, or logs |
| Driver privacy | Driver-private sentinels never reach passenger APIs, AI, events, replay bodies, or logs |
| AI isolation | Fake provider receives only allow-listed context |
| Assignment concurrency | Exactly one concurrent claim succeeds |
| Reservation concurrency | Exactly one active reservation succeeds for one canonical item |
| Idempotency | Same request replays; changed request conflicts; restart does not duplicate effects |
| Delivery | Failure injection rolls back all delivery writes; response-loss retry creates no duplicate |
| SSE | Authorization is revalidated; stale or out-of-order events are handled according to contract |
| Recovery | Interrupted work has deterministic recovery and terminal state |
| Stale clients | Stale versions return `409` or `412`; old responses do not overwrite newer state |

## 13. Review limitation

The source security review was static. It identified absent implementation and design gaps; it did not demonstrate a runtime exploit. Runtime security claims must be made only after the corresponding implementation and tests exist.

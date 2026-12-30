# Backend Security Review

**Project:** Lost & Found Tracking System
**Review date:** 2026-12-30
**Review type:** Static backend security and reliability review
**Status:** Findings are implementation gaps and design conflicts; no runtime exploit was confirmed

> **Authority note:** This file is review evidence. The normative security requirements are in [security-requirements.md](../architecture/security-requirements.md). Archived proposals are retained under [docs/archive/](../archive/README.md) for traceability.

## Scope and evidence

The repository contains architecture proposals and no executable backend security surface.

- [`backend/main.py`](../../backend/main.py) only prints a greeting.
- There are no backend routers, authentication dependencies, ORM models, Alembic migrations, services, or tests.
- The frontend contains only [`frontend/AGENTS.md`](../../frontend/AGENTS.md).
- The API and database contracts are explicitly marked as proposed, including [`docs/architecture/api-contracts.md`](../architecture/api-contracts.md) and [`docs/architecture/database-design.md`](../architecture/database-design.md).

Because no runtime implementation exists, this review does not report an observed exploit. The failure scenarios below describe what the confirmed missing controls or design conflicts would permit once implemented.

## 1. JWT authentication

**Status:** Confirmed missing implementation.

### Failure scenario

A forged, expired, revoked, or disabled-user token is accepted, or a token carrying an old role grants access after the account is disabled or its role changes.

### Root cause

No authentication code exists. The contract requires bearer tokens and active-account validation, but the refresh, revocation, and token scheme remain unresolved ([API contracts](../architecture/api-contracts.md), [architecture decisions](../architecture/architecture-decisions.md)).

### Required protection

Verify signature, algorithm, issuer, audience, `exp`, `nbf`, and `iat`; use short-lived access tokens; rotate refresh tokens with reuse detection; hash passwords with Argon2id or bcrypt; rate-limit login and refresh; return generic authentication errors; keep tokens and passwords out of logs.

### Database-level protection

Store normalized unique email, `password_hash`, `role`, and `is_active`; store refresh sessions with hashed token identifiers, expiry, revocation time, rotation lineage, and indexes. The database can enforce account state and session revocation; signature validation remains application-level.

### API-level protection

A shared dependency must parse the bearer token, load the current user, check `is_active`, and derive the actor and role from trusted server state. Login must not reveal whether the email or password was wrong. Refresh must reject revoked or replayed tokens.

### Automated test

Test valid login, wrong password, disabled user, expired token, wrong algorithm, wrong issuer/audience, revoked refresh token, refresh-token replay, role change after issuance, password not stored in plaintext, and absence of credentials in logs.

## 2. Passenger object-level authorization

**Status:** Confirmed missing implementation.

### Failure scenario

Passenger A substitutes Passenger B's UUID for a trip, case, message, event, reservation, or stream and reads or mutates B's data.

### Root cause

No query or service authorization exists. The documents require passenger scoping and `404` for cross-passenger access, but this is only a proposal ([business rules](../architecture/business-rules.md), [domain model](../architecture/domain-model.md)).

### Required protection

Derive the actor from the authenticated token; scope every passenger query by `passenger_id`; authorize trip, case, message, event, reservation, and stream relationships; never accept a client-supplied passenger or agent ID as authority; return `404` for inaccessible passenger-owned resources.

### Database-level protection

Use composite foreign keys such as `(trip_id, passenger_id)` referencing `trips(id, passenger_id)` and bind cases, reservations, and recipient IDs to the owning passenger. Make ownership immutable where required. Row-level security can provide defense in depth for direct database access.

### API-level protection

Enforce ownership in service and query layers, not only route role checks. Build explicit passenger DTOs and exclude internal fields. Recheck ownership on SSE connection and at safe stream boundaries.

### Automated test

Create two passengers with sentinel data. Have A request B's trip, case, messages, events, reservation, and AI stream; assert `404`, no sentinel leakage, and no state change. Repeat with guessed UUIDs and direct repository calls.

## 3. Agent ownership validation

**Status:** Confirmed missing implementation and confirmed design conflict.

### Failure scenario

An agent with the support role, but without the current assignment, reads a case, posts a note, reserves an item, or delivers it. A former owner continues using a stale page after transfer.

### Root cause

No ownership enforcement exists. There is also a confirmed document conflict: one proposal describes `current_operator_id` as "current or last operator when closed" ([Phase 08 ERD](../archive/architecture/Data-base-final-fatemeh/ERD.dbml)), while another requires the owner to be null unless the case is `IN_PROGRESS` ([V3 ERD](../archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml)). The API requires current ownership ([business rules](../architecture/business-rules.md)).

### Required protection

Require both the support role and the current open assignment for every restricted operation. Re-read ownership under the case lock before commit. Transfer must end the old assignment, create the new one, update the current owner, append an event, and persist idempotency in one transaction. Closing a case must clear current ownership and end the assignment.

### Database-level protection

Enforce one open assignment per case with a partial unique index on `case_assignments(case_id) WHERE ended_at IS NULL`. Add a deferred consistency check that `cases.current_operator_id` equals the open assignment and is null when not `IN_PROGRESS`. Keep assignment history append-only.

### API-level protection

Use a shared `require_current_case_owner` policy on reads, writes, reservations, notes, delivery, and SSE. Claim and transfer use compare-and-set or row locking. Former owners receive the contract-defined conflict or denial without learning private case data.

### Automated test

Run concurrent claims from multiple agents against PostgreSQL and assert one winner, one open assignment, and one event. Race transfer against message, note, reservation, and delivery writes. After a committed transfer, assert the former owner is denied. Close a case and assert no open assignment and no current owner remain.

## 4. Internal note privacy

**Status:** Confirmed missing implementation.

### Failure scenario

A passenger sees an internal note in a case response, event payload, replay response, or AI-generated summary. The AI provider receives the note in its prompt.

### Root cause

No note model, endpoint, DTO, or AI context builder exists. The documents require separation, but generic event JSON and replay payloads could carry private content if implemented without an allow-list ([API contracts](../architecture/api-contracts.md), [database design](../architecture/database-design.md)).

### Required protection

Store notes in a dedicated table and read them through a support-only path. Never include notes in passenger schemas, public events, AI prompts, summaries, logs, or general-purpose JSON payloads. Restrict note access to the current case owner under the approved policy.

### Database-level protection

Use a separate `internal_notes` table with `case_id` and `author_agent_id` foreign keys. Avoid storing note bodies in `case_events.metadata` or idempotency response payloads. Use separate database privileges or row-level security for support-only tables.

### API-level protection

Expose only the support note endpoint; do not expose a passenger note route. Construct passenger responses from explicit allow-listed fields. The AI context builder must select only passenger-visible messages and approved case metadata.

### Automated test

Insert a unique sentinel string into an internal note. Call passenger case, message, event, replay, and AI-stream endpoints; capture the fake provider prompt and logs; assert the sentinel never appears. Also assert a non-owner agent is denied.

## 5. Driver private information

**Status:** Confirmed missing implementation.

### Failure scenario

A passenger or AI prompt receives driver contact details, source references, private markers, or internal notes attached to a driver report.

### Root cause

No driver-report persistence or response filtering exists. The proposals include private fields such as `source_reference` and `private_marker`, while the API contract only says to omit them ([API contracts](../architecture/api-contracts.md), [domain model](../architecture/domain-model.md)).

### Required protection

Treat driver identity, contact data, source references, and private markers as a separate privacy boundary. Passengers receive only approved item fields and report counts. AI receives no driver-private data. Logs and event payloads must be redacted. Authorized support agents receive only the fields needed for their workflow.

### Database-level protection

Prefer a separate private driver-data table or restricted columns with explicit database privileges. Do not place private driver fields in general event JSON. Use encryption at rest where the data classification requires it and restrict access to the minimum support role.

### API-level protection

Serialize `FoundItemSummary` from an explicit public allow-list. Never return ORM objects directly. Require support authorization for driver-report endpoints and ensure replay responses contain only minimal, non-sensitive identifiers.

### Automated test

Insert sentinel driver name, phone, source reference, and private marker values. Verify passenger item and case responses, AI prompts, summaries, event payloads, and logs exclude every sentinel. Verify unauthorized agents cannot access the private fields.

## 6. AI prompt data isolation

**Status:** Confirmed missing implementation.

### Failure scenario

The model receives internal notes, driver-private data, another passenger's case messages, secrets, or stale context. A model response leaks that data back to a passenger.

### Root cause

No AI adapter or context builder exists. The architecture requires an allow-listed context and an injectable provider, but the prompt policy and retention rules remain open ([domain model](../architecture/domain-model.md), [architecture decisions](../architecture/architecture-decisions.md)).

### Required protection

Build context server-side for one authenticated case only. Allow-list message fields and approved case metadata; exclude notes, private driver fields, other cases, credentials, and internal events. Use an injectable provider interface, redact logs, preserve the passenger message before calling the provider, and treat model output as untrusted content.

### Database-level protection

Scope model runs to `(case_id, source_version)` with composite foreign keys and unique request keys. Persist only the minimum needed prompt metadata. If prompt content is retained, classify it, encrypt or restrict it, and apply an explicit retention policy.

### API-level protection

Authorize the case before building context; never accept arbitrary prompt context from the client. Revalidate ownership for streams. On successful human assignment, stop or cancel incompatible AI generation. Return a terminal failed or cancelled event without presenting partial output as complete.

### Automated test

Use a deterministic fake provider that records the exact prompt. Assert notes, driver sentinels, other-passenger messages, and secrets are absent. Test provider failure, timeout, malformed stream, cancellation, ownership transfer during streaming, and cross-case requests. The test must run offline without an API key.

## 7. Concurrent case assignment

**Status:** Confirmed missing implementation.

### Failure scenario

Two agents claim the same unowned case simultaneously and both become owners. A transfer races with a note, reservation, or delivery, leaving the current owner, assignment history, and event log inconsistent.

### Root cause

No claim or transfer transaction exists. The documents specify a partial unique index and row locking, but no schema or service implements them ([business rules](../architecture/business-rules.md), [database design](../architecture/database-design.md)).

### Required protection

Implement claim and transfer as one transaction: lock the case row, verify eligibility and current owner, close the prior assignment, open the new assignment, update the owner, append one event, and store the idempotency result. A Python availability read alone is insufficient.

### Database-level protection

Add the partial unique index on open assignments, a check or deferred trigger tying the current owner to the open assignment, composite case/user foreign keys, and append-only assignment/event history. Use `SELECT ... FOR UPDATE` or compare-and-set updates on the case row.

### API-level protection

Expose claim and transfer only to support agents. Return `409 CASE_ALREADY_CLAIMED` for a losing claim. Require current ownership for transfer and all subsequent mutations. Replay the stored result for an identical idempotent retry.

### Automated test

Use independent PostgreSQL connections with a synchronization barrier. Run many simultaneous claims against one case; assert exactly one success, one open assignment, one claim event, and stable `409` responses for losers. Race transfer against restricted writes and assert only the owner at commit succeeds.

## 8. Concurrent reservations

**Status:** Confirmed missing implementation and confirmed physical-identity design gap.

### Failure scenario

Two agents reserve the same physical item for different cases, both pass an earlier availability read, and two active reservations or contradictory item states are committed. Two driver reports for one physical object may also receive different item IDs, allowing one reservation on each alias.

### Root cause

No reservation transaction or constraint exists. The proposed partial unique index is not implemented. The cross-architecture review also confirms that uniqueness per item ID cannot prevent duplicate physical identity when separate reports create separate IDs ([database architecture review](issue-11-database-architecture-review.md)).

### Required protection

Resolve physical identity before an item becomes reservable. Lock the canonical item row in deterministic order, verify item status, case eligibility, current agent ownership, recipient, and identity-review state, then insert the active reservation, update item state, append an event, and store idempotency in one transaction.

### Database-level protection

Enforce `UNIQUE(found_item_id) WHERE status = 'ACTIVE'`. Add check constraints for legal reservation states, a consistency trigger preventing an active reservation and non-reserved item state from diverging, composite foreign keys binding the case recipient, and protection against reserving merged, withdrawn, or ambiguous roots.

### API-level protection

Require current case ownership and derive the recipient from the case. Return `409 ITEM_UNAVAILABLE` for a losing request. Reject reservations against unresolved or merged aliases. Replay identical idempotent retries without creating a second reservation.

### Automated test

Run two independent PostgreSQL connections with a barrier against one item; assert one active reservation, one `201`, one `409`, one event, and consistent item state. Repeat through two report aliases for one physical object. Insert a duplicate active reservation directly and assert PostgreSQL rejects it. Race cancellation, reservation retry, and delivery.

## 9. Idempotency

**Status:** Confirmed missing implementation.

### Failure scenario

A client times out after a committed case creation, claim, reservation, cancellation, or delivery and retries, creating duplicate business effects or duplicate confirmation messages. Reusing a key with a different target returns the old result. Restarting the process loses deduplication state.

### Root cause

No idempotency middleware, table, or transaction integration exists. The documents require database-backed records, but retention and exact scope are still open ([API contracts](../architecture/api-contracts.md), [database design](../architecture/database-design.md)).

### Required protection

Persist actor, operation scope, key, normalized request hash, response status/body, and expiry in the same transaction as the business change. Reject the same key with a different request using `409 IDEMPOTENCY_KEY_REUSED`. Use stable `client_message_id` values for messages. Never rely on an in-memory dictionary.

### Database-level protection

Add a unique constraint on `(scope, actor_user_id, operation, key)`, store the request hash and original response, and index expiry. Add unique constraints for human messages and delivery operation references. The business row and idempotency row must commit or roll back together.

### API-level protection

Read the key from the request header, derive the actor from authentication, scope by operation, and replay only after reauthorizing access to the stored result. Return the original status and body for an identical retry; return a conflict for changed input.

### Automated test

Test same key/same body, same key/different body, same key across different actors, same key across different operations, concurrent duplicate requests, response loss after commit, and application restart between commit and retry. Assert one business row and one durable result.

## 10. Atomic delivery

**Status:** Confirmed missing implementation.

### Failure scenario

A reservation is marked delivered while the item, case, assignment, event, confirmation message, or idempotency record is missing. A retry after a lost HTTP response creates a second confirmation. A failure halfway through leaves partial state.

### Root cause

No delivery service or transaction exists. The documents describe the required transaction, but there is no schema, migration, or implementation ([business rules](../architecture/business-rules.md), [database design](../architecture/database-design.md)).

### Required protection

Perform delivery in one database transaction: lock the item and active reservation; verify current owner, recipient, and state; transition the reservation and item; close the case and end the assignment; append the event; insert exactly one confirmation message; store the idempotency result. Make no external network call inside the transaction. Emit notifications after commit or through an outbox.

### Database-level protection

Add terminal-state check constraints, a unique delivery reference per reservation, composite foreign keys binding reservation, case, and recipient, a deferred consistency trigger requiring matching case/item/reservation terminal state, and append-only history protections.

### API-level protection

Require current case ownership and the active reservation. Return a stable conflict for an already delivered or cancelled reservation unless the request is the identical idempotent replay. Reauthorize replay access and return only permitted fields.

### Automated test

Inject a failure after each delivery write and assert complete rollback. Commit delivery, lose the response, restart the application, and retry; assert one delivery, one confirmation, and one receipt. Race cancellation and delivery and assert one legal terminal outcome. Verify an old owner cannot deliver after transfer.

## 11. Server restart and recovery

**Status:** Confirmed missing implementation.

### Failure scenario

The process restarts after a request commits but before the response is sent. A retry duplicates the operation because deduplication was in memory. An interrupted AI run is shown as completed. An expiry worker frees an item while a reservation remains active. An outbox event is lost or delivered twice.

### Root cause

No process, worker, durable idempotency store, model-run lifecycle, or outbox exists. The architecture requires database-backed idempotency and durable message state, but implementation is absent; retention and outbox policy are still open ([architecture decisions](../architecture/architecture-decisions.md), [testing strategy](../architecture/testing-strategy.md)).

### Required protection

Keep all authoritative state in PostgreSQL. Use durable idempotency records, transactional state transitions, recoverable model-run states, unique outbox event IDs, and idempotent workers with leases or claim tokens. On startup, recover or fail pending work deterministically. Never mark a partial AI message as completed.

### Database-level protection

Persist idempotency records, model-run states, outbox rows, reservation terminal states, and unique event IDs. Use transactions for every state transition and unique constraints for worker claims and event deduplication. Add indexes for recovery and lease expiry.

### API-level protection

A retry after restart must resolve through the same durable idempotency key. SSE reconnection must use persisted message or turn IDs and emit terminal state only after a committed outcome. AI provider failure returns `503 AI_UNAVAILABLE` while preserving the passenger message.

### Automated test

Restart the application between commit and retry; assert one business effect. Kill workers during AI generation, expiry, and outbox delivery; restart and assert deterministic recovery. Run duplicate expiry workers and duplicate outbox consumers. Reconnect SSE and assert no partial response is presented as completed.

## 12. Stale frontend responses

**Status:** Confirmed missing implementation.

### Failure scenario

A delayed response from an older request overwrites newer case, ownership, reservation, or delivery state in the browser. A user acts on a stale owner or availability display. An old SSE event arrives after a transfer and changes the UI back to the former owner.

### Root cause

No frontend implementation exists, and the backend contract does not yet implement versioned responses or optimistic concurrency. The architecture proposes `version` fields, but no API behavior or client request sequencing exists ([domain model](../architecture/domain-model.md), [frontend instructions](../../frontend/AGENTS.md)).

### Required protection

Treat the backend as authoritative. Return monotonic resource versions or ETags; require an expected version for contested mutations; reject stale writes with a conflict. In the client, cancel or ignore older responses using request generation IDs, reconcile on reconnect, and process SSE events by sequence or version. Client-side checks remain presentation only.

### Database-level protection

Maintain `version` or `revision` columns and perform compare-and-set updates such as `UPDATE ... WHERE id = :id AND version = :expected_version`. Store monotonic event sequence numbers and unique event IDs. Use the same version check in transfer, reservation, cancellation, delivery, and status updates.

### API-level protection

Include version or ETag in responses. Accept `If-Match` or an explicit expected version for contested commands. Return `409` or `412` with only safe current state. Preserve event ordering and provide a resumable cursor for SSE.

### Automated test

Delay an older response until after a newer response and assert the client ignores it. Transfer a case from A to B, then submit a stale A mutation and assert rejection. Test two browser tabs, out-of-order SSE events, reconnect after missed events, and stale reservation or delivery actions. Assert the database state remains authoritative.

## Review limitations

- This was a static review.
- No PostgreSQL integration tests or runtime security tests were available to execute.
- No application files were modified during the review.

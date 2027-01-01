# Critical Business Rules

**Status:** Consolidation baseline; decisions are governed by their status and approval evidence in [decision-register.md](decision-register.md) (§ Approval log)
**Authority:** These are domain invariants. Services validate intent; PostgreSQL constraints and transactions close race windows.

## Identity and vocabulary

1. The canonical authentication identity is normalized unique `email` pending D-011; `users.email` stores only the D-011 canonical normalized ASCII form, no active `username` field exists, and the PostgreSQL unique constraint is authoritative. The shared application normalizer enforces the full D-011 rule; the DB `lower(email)` check is only a storage invariant.
2. User roles, status values, sender/actor types, event types, and canonical field names follow the D-022 vocabulary baseline. PostgreSQL `CHECK` constraints reject values outside that baseline.
3. D-022 fixes names and baseline value sets only; it does not decide reservation expiry (D-005), owner-pointer semantics (D-009), case lifecycle/reopening (D-018, approved separately), future roles/workload (D-019, approved separately), schema approval (D-021), match-required reservation policy (D-026, approved separately), or the identifier choice/normalization (D-011).

## Case ownership

1. A case has at most one current support owner. PostgreSQL enforces at most one open `case_assignments` row per case with a partial unique index on `case_id WHERE ended_at IS NULL`.
2. `cases.assigned_agent_id` is the current-owner pointer. It must equal the agent on the one open assignment and must be null outside `IN_PROGRESS`.
3. Claim is compare-and-set: only one agent can transition an eligible `WAITING_FOR_AGENT` case to `IN_PROGRESS`. Losers receive `409 CASE_ALREADY_CLAIMED`.
4. Transfer is atomic: verify current owner, end the prior assignment, insert the new assignment, update `assigned_agent_id`, append a `TRANSFERRED` event, and persist the idempotency result in one transaction.
5. Every owner-only read or write checks the current open assignment under the relevant transaction or lock. A former owner immediately loses restricted access after transfer.
6. Opening a case does not stop AI. A successful human claim or assignment stops or cancels the active AI turn according to the approved stream semantics.
7. Closing a case ends the open assignment and clears `assigned_agent_id`. The last agent remains traceable through assignment history.

## Passenger isolation and privacy

1. Every passenger-owned query is scoped to the authenticated `passenger_id`.
2. Cross-passenger access to trips, cases, messages, events, reservations, and receipts returns `404` where existence is sensitive.
3. Composite foreign keys bind a case to its passenger's trip and a reservation to the case passenger.
4. Internal notes are stored separately from messages and have no passenger endpoint.
5. Internal notes, driver-private fields, source references, private markers, and non-public event payloads never enter passenger DTOs, public events, idempotency replay bodies, logs, or AI context.
6. Driver identity/contact details and private markers are restricted data. Passenger responses expose only allow-listed item fields and permitted report counts.
7. Support access to private fields is limited to fields required by the workflow.

## Reservation concurrency

1. A physical item has at most one active reservation. PostgreSQL enforces this with a partial unique index on `reservations(found_item_id) WHERE status IN ('ACTIVE', 'DELIVERED')`. The delivered row prevents reuse after handoff; cancelled rows do not block a later eligible reservation.
2. Reservation command locks the canonical item row, verifies the item is not withdrawn, merged, or under identity review, verifies the case is eligible, checks current case ownership and recipient, and then inserts the active reservation and records the event in one transaction.
3. A competing request gets a deterministic conflict and cannot create a second reservation, even if both requests passed an earlier availability read.
4. A retry with the same idempotency key returns the original reservation. Reusing a key with different input is rejected.
5. Delivered or withdrawn items cannot be reserved. A merged item cannot be reserved; its active canonical root must be used.
6. Automatic reservation expiration is not part of the consolidation baseline. If D-005 approves expiry, the expiry transition must use the same transactional path as cancellation.
7. Reservation cancellation requires a non-empty reason and the current case owner. It targets a specific `reservation_id`; an old cancellation must never alter a newer reservation.
8. Cancellation locks the item and reservation, verifies the reservation is `ACTIVE`, sets it to `CANCELLED`, records actor/time/reason, appends an event, and stores the idempotency result in one transaction.
9. A same-key retry returns the cancellation result. A distinct command against an already cancelled or delivered reservation returns a stable conflict/current state and never alters history.

## Duplicate messages and retries

1. Each human message has a stable `client_message_id`, unique within its case and sender. A duplicate submit returns the persisted message.
2. AI turns use a unique `request_key` within the case. Token chunks are not independently persisted as completed messages. Persist the assistant message as complete only after successful completion; retain explicit failed or cancelled state where useful.
3. The passenger's initial case report and first message commit before AI invocation. AI timeout or failure cannot erase or duplicate the report.
4. For every retryable command, `idempotency_records` stores actor, operation, request key, request hash, response status/body, and completion state in the same transaction as the business change.
5. Same actor + operation + key + same normalized request returns the stored result. Same key with different input returns `409 IDEMPOTENCY_KEY_REUSED`.
6. Reauthorize access before replaying a stored result. Never replay sensitive full resources solely because a key matches.
7. External notifications and stream events occur after commit. Under D-015, no transactional outbox is added in the first implementation slice unless product requirements demand durable notification delivery; if an outbox is later required, use unique event IDs and idempotent consumers.

## Driver reports and physical identity

1. `DriverReport` is an observation; `FoundItem` is the canonical physical item. Multiple reports may be attached to one item, and a report cannot belong to two items.
2. A driver report may be stored without `found_item_id` and linked later by an authorized agent.
3. Linking reports is explicit and all-or-nothing. If any report is already linked to a different item, reject the whole link request and leave all rows unchanged.
4. Keep original report content, source reference, private marker, and tracking code. Linking or merging must not destroy provenance.
5. Unique normalized `tracking_code` prevents duplicate report ingestion. Idempotency keys distinguish a retry from a distinct source submission.
6. Physical identity reconciliation requires authorized human confirmation. The system must not automatically infer that two found-item records describe the same object based only on matching descriptions or tracking text.
7. A merge records `item_events`, preserves historical references, rejects cycles, and must not invalidate an active reservation or delivery history.
8. Ambiguous, merged, withdrawn, or review-required items are not reservable.

## Matching

1. A `CaseItemMatch` records an agent's evaluation of one case against one found item.
2. `(case_id, found_item_id)` is unique. Status is `CANDIDATE`, `CONFIRMED`, or `REJECTED`.
3. A confirmed match records a comparison decision; it does not reserve the item.
4. Under D-026, a confirmed match is required when the matching workflow is active; an explicit PM-approved product exception is the only path to reservation without a match. The baseline `match_id` field remains optional at the schema level and is validated when present.
5. Match changes append audit evidence and must not alter another case's match.

## Atomic delivery

1. Delivery is one database transaction: lock the item and active reservation; verify current case ownership, recipient, item eligibility, and legal state; transition the reservation to `DELIVERED`; close the case; end the active assignment; clear `assigned_agent_id`; append a case event; insert exactly one system confirmation message; and store the idempotency result and minimal receipt.
2. A failure anywhere before commit rolls all delivery writes back. No external network call occurs inside the transaction.
3. If commit succeeds but the HTTP response is lost, retry returns the prior delivery result and does not insert another confirmation. Receipt access after ownership changes is proposed in D-008 (not approved).
4. If an item is already delivered through another command, return the existing result only when the same idempotency command applies; otherwise return a conflict.
5. SSE or push updates are emitted after commit. Under D-015, no outbox is added in the first implementation slice unless product requirements demand durable notification delivery.
6. Under D-007, delivery is a recorded physical handoff confirmed by the authorized agent; no signature or proof is collected in v1 unless the product requires it.

## AI context isolation

1. Authorize the case before building context.
2. Build context server-side for exactly one case from an explicit allow-list of passenger-visible messages and approved case metadata.
3. Exclude internal notes, driver-private fields, other passengers' data, unrelated cases, credentials, and non-public events.
4. Treat model output as untrusted input.
5. Persist the passenger's message before invoking the provider.
6. Do not hold a database transaction open while calling or streaming from the provider.
7. Do not mark partial output as a completed assistant message.
8. Default to not retaining raw prompt content; persist minimal model-run metadata unless a retention decision permits more. See D-013.
9. A successful human claim or assignment cancels or stops an active AI turn according to the stream contract.

## Server restart and recovery

1. PostgreSQL is the source of truth for workflow state.
2. `model_runs` and other background work use durable states.
3. Workers use leases or claim tokens where concurrent execution is possible and must be idempotent.
4. An interrupted AI turn must not appear completed.
5. Idempotency state must survive process restarts; in-memory dictionaries are insufficient.
6. Startup recovery behavior must be deterministic and tested.

## Stale clients and event ordering

1. Backend state is authoritative.
2. Contested mutations use monotonic resource versions or ETags. The exact transport is D-017; stale writes must return a safe `409` or `412`.
3. SSE events use stable IDs and persisted event or message IDs. Under D-014, v1 SSE supports AI turns; durable delivery of all case updates is not promised until cursor retention and replay semantics are specified.
4. Clients must ignore older responses and events and reconcile after reconnect.
5. A stale browser view must never authorize a mutation; the backend rechecks ownership and state at commit.

## Audit and history

1. `case_events` and `item_events` are append-only.
2. Closed `case_assignments`, terminal `reservations`, and historical messages must not be deleted or rewritten by normal application operations.
3. Every contested command records an `operation_id` that correlates the business row, event, message, and idempotency result.
4. Parent deletion must not cascade away audit or reservation history.

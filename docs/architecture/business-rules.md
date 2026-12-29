# Critical Business Rules

These are domain invariants, not frontend conveniences. Services validate intent; PostgreSQL constraints and transactions close race windows.

## Case ownership

1. A case has at most one current support owner. The database enforces at most one unreleased assignment per case with a partial unique index.
2. Claim is compare-and-set: only one agent can transition an unowned eligible case to owned. Losers receive `409 CASE_ALREADY_CLAIMED`.
3. Transfer is atomic: verify current owner, release prior assignment, add new assignment, update current owner, append event, and persist idempotency result in one transaction.
4. Every agent-only read/write checks current assignment, not stale UI state or merely the agent role. A former owner immediately loses access after transfer.
5. Opening a case does not stop AI. A successful human claim/assignment stops or cancels the current AI turn according to stream semantics.

## Reservation concurrency

1. A physical item has zero or one active reservation, enforced by PostgreSQL partial unique index on `reservations(found_item_id) WHERE status='ACTIVE'`.
2. Reservation command locks the item row and checks item status, case eligibility, current agent ownership, and recipient. Then it inserts the active reservation and changes item state within one transaction.
3. A competing request gets a deterministic conflict and cannot create a second reservation, even if both requests passed an earlier availability read.
4. A retry with the same idempotency key returns the original reservation. Reusing a key with different input is rejected.
5. Delivered or withdrawn items cannot be reserved. A cancelled/expired reservation is historical; a later reservation may be created only if product policy allows it and item state has returned to available.

## Duplicate messages and retries

1. Each client message has a stable `client_message_id`, unique within its case and sender. Duplicate submit returns the persisted message.
2. AI turn has a unique turn/idempotency key. Token chunks are not independently persisted as completed messages. Persist the assistant message as complete only after successful completion; retain explicit failed/cancelled state only if useful to support and never present partial output as final.
3. Passenger's initial case report and first message commit before AI invocation. AI timeout/failure cannot erase or duplicate the report.
4. For every retryable command, record actor, scope, key, request hash, and response in the same transaction as the business change. Return stored result for identical retries.
5. External notifications/stream events occur after commit. If they must be guaranteed, use an outbox with unique event IDs and idempotent consumers.

## Driver report merging

1. `DriverReport` is an observation; `FoundItem` is the canonical physical item. Multiple reports may be attached to one item, and a report cannot belong to two items.
2. Merge is an explicit agent-confirmed operation. It links reports to an existing canonical item; it must not silently infer that two physical items are identical based solely on matching descriptions/tracking text.
3. Merge all selected reports atomically. If any report is already linked to a different item, reject the whole merge with conflict and leave all rows unchanged.
4. Keep original report content, source reference, and tracking code. Merging must not destroy provenance. Append an auditable case/event record where a relevant case is affected (and consider a dedicated item event stream if not).
5. Unique normalized tracking codes prevent duplicate report ingestion; idempotency keys distinguish a retry from an actual duplicate source submission.

## Reservation cancellation

1. Cancellation requires a non-empty reason and authorized current case owner.
2. Lock the item and reservation, verify the reservation is active, set `CANCELLED`, record actor/time/reason, set item `AVAILABLE`, append event, and save idempotency result in one transaction.
3. Same-key retry returns the cancellation result. A new command against already cancelled/delivered/expired state returns a stable conflict/current state and never alters history.
4. If expiration exists, an expiry worker uses the same transactional transition. It must not free an item while the reservation is still active.

## Atomic delivery

1. Delivery is one database transaction: lock item and active reservation; verify agent owns the case and case belongs to the reservation recipient; transition reservation and item to delivered; close/resolve case according to approved lifecycle; append event; insert one system confirmation message; store idempotent response.
2. A failure anywhere before commit rolls all delivery rows back. No external call is made within the transaction.
3. If commit succeeds but HTTP response is lost, retry returns the prior delivery result and does not insert another confirmation.
4. If item is already delivered through another command, return the existing result only when the same idempotency command applies; otherwise conflict.
5. SSE/push updates are emitted after commit. Use outbox if loss of notification is unacceptable.

## Passenger isolation and privacy

Every case/trip/message query is scoped to the authenticated passenger ID. Cross-passenger IDs return `404`. Internal notes, driver contact/source data, and agent-only events never enter passenger schemas or AI context. Case ownership is checked on every request, including long-lived SSE connections.

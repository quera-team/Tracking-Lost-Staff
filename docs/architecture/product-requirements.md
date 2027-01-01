# Product Requirements

**Status:** Consolidated baseline from existing repository documents; decisions are governed by their status and approval evidence in [decision-register.md](decision-register.md) (§ Approval log)
**Authority:** This is the single product-requirements document. It consolidates the former `README.md` workflow sections and the archived `senario.md` without adding new product features.

## 1. Purpose and scope

The Lost & Found Tracking System helps passengers report lost belongings and helps support agents identify, reserve, and deliver found items. The AI assistant asks follow-up questions, streams responses, and prepares conversation summaries for support agents.

In scope:

- Passenger authentication, trip context, lost-item reporting, AI conversation, and human-support requests.
- Support-agent case review, ownership, communication, internal notes, found-item registration, driver-report linking, matching, reservations, cancellation, and delivery.
- Passenger privacy, driver-private data protection, internal-note privacy, AI context isolation, concurrency safety, idempotency, recovery, and stale-client handling.

Out of scope for this consolidation:

- Application implementation, ORM models, migrations, endpoints, frontend components, and background workers.
- Product features not already described in the repository.
- Deployment and operations documentation, which is deferred under D-025 until deployment target, environment ownership, backup and retention, and operational requirements are approved.

## 2. Actors

| Actor | Responsibilities |
|---|---|
| Passenger | Authenticates, selects a trip when the trip requirement is applicable, reports a lost item, communicates with the AI assistant and support, and follows their case. |
| Support Agent | Reviews cases, claims or receives ownership, communicates with passengers, records internal notes, registers found items and driver reports, compares reports, reserves items, and records delivery. |
| AI Assistant | Asks follow-up questions, streams responses, and prepares summaries for support agents under server-side authorization and privacy controls. |

The AI assistant is not a user or database principal. It operates through the backend's provider boundary.

## 3. Core workflows

### 3.1 Passenger reporting workflow

1. The passenger authenticates.
2. The passenger selects a trip when trip association is required by the approved product decision.
3. The passenger creates a lost-item case with an initial message.
4. The backend persists the case, initial message, and case event before invoking AI.
5. The AI assistant processes the conversation and streams a response.
6. The passenger may request human support.
7. The passenger can access only their own trips, cases, messages, events, and receipts.

If AI processing fails, the passenger's case and original message remain stored. Incomplete AI output must not be presented as a completed assistant message.

### 3.2 Support case workflow

1. A support agent views the queue of eligible cases.
2. An agent claims an unowned case; only one concurrent claim succeeds.
3. The successful claim creates the current assignment and stops or cancels an active AI turn according to the approved stream semantics.
4. The current owner communicates with the passenger, records internal notes, and manages case state.
5. Ownership may be transferred atomically; the former owner immediately loses restricted access.
6. The current owner records the final disposition. Delivery closes the case through the atomic delivery transaction.

Opening a case does not by itself stop AI streaming. A successful human claim or assignment does.

### 3.3 Found-item and driver-report workflow

1. A support agent registers a found item and one or more driver reports.
2. A driver report may initially be unlinked from a canonical found item.
3. A support agent explicitly links reports to a canonical item or confirms that reports describe the same physical item.
4. Multiple driver reports may reference one physical item while preserving report provenance.
5. Physical identity reconciliation requires authorized human confirmation; the system must not automatically treat two records as the same object.
6. Ambiguous, merged, or withdrawn items must not be reservable.

### 3.4 Matching and reservation workflow

1. A support agent evaluates a case against a found item and records a candidate, confirmed, or rejected match.
2. The current case owner requests a reservation for an eligible found item.
3. The backend verifies current ownership, item eligibility, recipient, optional match, and reservation eligibility in one transaction.
4. PostgreSQL allows at most one active reservation per physical item.
5. A competing request receives a deterministic conflict.
6. Cancellation targets a specific reservation and requires a non-empty reason.
7. A cancelled reservation remains historical. Re-reservation is allowed only when the item is eligible under the approved product policy.

### 3.5 Delivery workflow

1. The current case owner confirms delivery.
2. The backend locks the item and active reservation and verifies ownership, recipient, and legal state.
3. The reservation becomes `DELIVERED`, the case becomes `CLOSED`, the active assignment ends, and current ownership is cleared.
4. The backend appends a case event, inserts exactly one passenger confirmation message, and stores the idempotency result and minimal receipt.
5. All database writes commit or roll back together.
6. If the response is lost after commit, retry behavior is intended to follow the proposed receipt-replay policy in D-008, which is not approved.

Under D-007, delivery means a recorded physical handoff confirmed by the authorized agent; no signature or proof is collected in v1 unless the product requires it.

### 3.6 AI conversation and summary workflow

1. The backend authorizes the case before building AI context.
2. The context builder uses an explicit allow-list for one case.
3. The provider receives passenger-visible messages and approved case metadata only.
4. Internal notes, driver-private data, other passengers' data, secrets, and non-public events are excluded.
5. Model runs have durable states and can be recovered after restart.
6. Summaries are drafts until reviewed and approved by an authorized support agent.

## 4. Functional requirements

### 4.1 Identity and access

- Users authenticate with a normalized unique email and password; email is the canonical authentication identifier pending confirmation in D-011, and the deterministic normalization rule is proposed in that decision.
- Access tokens are short-lived signed JWTs; refresh uses an opaque random token stored hashed server-side, rotated on use, with reuse detection and revocation, delivered in a Secure, HttpOnly, SameSite cookie if the deployment and browser model support it (D-010).
- Roles are `PASSENGER` and `SUPPORT_AGENT` (D-022 vocabulary baseline; under D-019, no supervisor or administrator role and no case workload limit are added in v1).
- Passengers access only their own trips, cases, messages, events, reservations, and receipts.
- Support agents require the support role and, for owner-only operations, the current open case assignment.
- Cross-passenger object access returns `404` where existence is sensitive.

### 4.2 Case management

- A case represents one lost-item report pending confirmation in D-002.
- A case has one current owner at most and retains assignment history.
- Case statuses are `AI_ACTIVE`, `WAITING_FOR_AGENT`, `IN_PROGRESS`, and `CLOSED` in the consolidation baseline.
- Case priorities are `NORMAL`, `HIGH`, and `URGENT`.
- Case lifecycle follows D-018: v1 prefers terminal `CLOSED` with no reopen, a new report creates a new case, and no uniqueness constraint on passenger, trip, or item is added until duplicate-report policy is decided; an explicit transition table is required before implementation.
- Trip association remains open in D-001.

### 4.3 Conversation and notes

- Messages support sender types `PASSENGER`, `AGENT`, `AI`, and `SYSTEM`.
- Message delivery states are `PENDING`, `COMPLETED`, `FAILED`, and `CANCELLED`.
- Human messages use a stable `client_message_id` for retry safety.
- Internal notes are stored separately from messages and are visible only to authorized support users.
- Internal notes are never returned to passengers, included in AI context, or placed in public events or replay payloads.

### 4.4 Found items, reports, and matches

- `DriverReport` is an observation; `FoundItem` is the canonical physical item.
- Driver reports may be unlinked until an authorized agent links them.
- Multiple reports may reference one physical item.
- Tracking codes are normalized and unique.
- Driver identity/contact details, source references, and private markers are restricted data and are never returned to passengers or sent to AI.
- Case-item matches use statuses `CANDIDATE`, `CONFIRMED`, and `REJECTED`.
- Under D-026, a confirmed match is required when the matching workflow is active; an explicit PM-approved product exception is the only path to reservation without a match.
- Found-item availability is derived from reservations and eligibility flags; it is not a competing stored status.

### 4.5 Reservations and delivery

- Reservation statuses are `ACTIVE`, `CANCELLED`, and `DELIVERED`.
- A physical item has at most one active reservation and cannot be reserved again after delivery.
- Reservation cancellation requires a non-empty reason and the current case owner.
- Reservation expiration is open in D-005; the consolidation baseline does not define automatic expiry.
- Delivery is transactional and idempotent.
- Delivery proof is excluded from v1 under D-007; receipt replay after ownership changes remains open in D-008.

### 4.6 AI and real-time behavior

- AI context is server-built and allow-listed for one authorized case.
- Passenger messages are persisted before AI invocation.
- Partial AI output is not marked completed.
- AI tests run offline with deterministic fakes.
- Under D-014, v1 SSE supports AI turns and persisted event or message IDs; durable delivery of all case updates is not promised until cursor retention and replay semantics are specified.
- Under D-015, no transactional outbox is added in the first implementation slice unless product requirements demand durable notification delivery; database state remains authoritative and notifications are emitted after commit.

## 5. Business rules

Normative invariants, ownership rules, concurrency rules, privacy boundaries, idempotency rules, and delivery transaction requirements are defined in [business-rules.md](business-rules.md). Security requirements are defined in [security-requirements.md](security-requirements.md).

## 6. Non-functional requirements

| Requirement | Expected behavior |
|---|---|
| Security | Enforce authentication and object-level authorization on the backend. |
| Privacy | Never expose internal notes, driver-private data, or another passenger's data. |
| Data integrity | Enforce uniqueness and referential invariants in PostgreSQL. |
| Concurrency | Handle simultaneous case claims and reservations safely. |
| Reliability | Preserve passenger reports when AI fails; recover durable work after restart. |
| Consistency | Commit delivery-related changes atomically. |
| Idempotency | Repeated requests do not duplicate business effects. |
| Stale clients | Reject stale contested writes and prevent older responses from overwriting newer state. |
| Real-time updates | Support AI streaming with persisted event or message IDs under D-014; no durable delivery promise for all case updates. |
| Testability | AI tests work offline without API keys or Internet access. |
| Maintainability | Keep business modules separated and document shared contracts once. |

## 7. Scenarios

1. **Passenger reports a lost item:** the report is stored, the passenger can access only their own case, and AI failure does not delete the report.
2. **Two agents claim one case:** exactly one current assignment succeeds; the other receives a conflict.
3. **Two cases compete for one physical item:** exactly one active reservation succeeds; the losing case remains open.
4. **Duplicate driver reports:** multiple tracking codes can reference one physical item without allowing multiple active reservations.
5. **Agent transfers a case:** the new owner becomes authoritative; the former owner's restricted request is rejected.
6. **Server failure during delivery:** delivery is either fully rolled back or fully committed; retry does not create a duplicate confirmation.

## 8. Unapproved decisions and approved decisions

The following decisions are `OPEN` or `PROPOSED` and require explicit approval; they are not silently resolved by this document:

- D-001: trip association on case creation (OPEN).
- D-002: case-to-lost-item cardinality (PROPOSED).
- D-003: multiple cases referring to one found item (PROPOSED).
- D-004: physical-item identity reconciliation (PROPOSED).
- D-005: reservation expiration (OPEN).
- D-006: reservation cancellation authority (PROPOSED).
- D-008: delivery receipt replay after access changes (PROPOSED).
- D-009: current owner representation (PROPOSED).
- D-011: authentication identifier and email normalization (PROPOSED).
- D-012: former-agent read access (PROPOSED).
- D-013: AI context and prompt retention (PROPOSED).
- D-016: idempotency retention and replay (PROPOSED).
- D-017: optimistic concurrency and stale clients (PROPOSED).
- D-021: canonical database schema baseline (PROPOSED).
- D-022: canonical role, status, and field vocabulary (PROPOSED).
- D-024: documentation ownership and maintenance (PROPOSED).

The following decisions are `APPROVED` in [decision-register.md](decision-register.md) § Approval log: D-007, D-010, D-014, D-015, D-018, D-019, D-020, D-023, D-025, and D-026. Their approved recommendations are reflected in this document and the other canonical documents.

See [decision-register.md](decision-register.md) for status, alternatives, recommendations, approval evidence, and impacted documents.

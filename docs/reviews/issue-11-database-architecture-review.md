# Database Architecture Review — Issue #11

**Lost & Found Tracking System** · PostgreSQL · 30 December 2026
**Review status** · Ready for team review · **Schema status** · Proposed, pending decisions in §13
**Baseline** · [develop @ 982c0a6](https://github.com/quera-team/Tracking-Lost-Staff/tree/982c0a6e737fd1eeb42a9088440b470b757dbdfc) · [Review brief](https://github.com/quera-team/Tracking-Lost-Staff/issues/11#issuecomment-8190159932) · [Consolidation #15](https://github.com/quera-team/Tracking-Lost-Staff/issues/15)

> **Authority note:** This file is review evidence. The canonical database baseline is [database-design.md](../architecture/database-design.md), and unresolved choices are tracked in [decision-register.md](../architecture/decision-register.md).

## 1. Executive Summary

**Recommendation — adopt a revised Phase 08 model with 17 tables.** Keep delivery on the reservation, retain item-level audit events, and restore the case–item matching relationship. Carry forward V3’s composite foreign keys, protected history and ownership checks. This keeps one record of each reservation outcome while preserving the evidence behind it.

**The principal risk is identity.** A unique index can prevent two reservations for one item ID. If reports F-71 and F-82 create different IDs for the same object, both reservations can succeed. Before approving the design, agree on who confirms physical identity, how competing reports are reconciled and when an item becomes reservable.

Two further decisions block sign-off. The team must define how a delivery receipt can be replayed after ownership ends and whether one case can ever represent multiple objects. Both affect database constraints and public API behavior.

## 2. Review Scope and Methodology

This read-only assessment compares the original ERD, shared domain and database proposals, two generations of Fatemeh’s design and Saghi V3. It traces the six issue invariants through keys, nullability, lifecycle transitions, authorization, retries and transaction boundaries.

**Evidence standard.** A declared relationship, a constraint described in a note and executable guard SQL provide different levels of assurance. Section 5 identifies the strongest available evidence and the remaining gap. Sections 7–12 propose a target design. Product assumptions remain open until approved.

## 3. Reviewed Documents

| Source | Evidence used |
|---|---|
| [README](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/README.md) · [Scenario](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/senario.md) | 4+1 scenarios, duplicate reports, concurrency and failure outcomes |
| [Architecture decisions](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/architecture-decisions.md) · [Business rules](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/business-rules.md) | Ownership, physical identity, transaction and privacy boundaries |
| [Domain model](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/domain-model.md) · [Database design](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/database-design.md) | Aggregates, types, locks, indexes and retention |
| [Database schema](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/database_schema.md) · [Original ERD](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/ERD.svg) | Legacy keys and relationships. The SVG resolves column names missing from the Markdown tables |
| [Fatemeh V1](https://github.com/quera-team/Tracking-Lost-Staff/tree/2ca42f61c533488fbab33f019187a7ab523450b7/docs/architecture/database-design-proposal-fatemeh) | Historical DBML, presentation, dictionary and workflow. The [removal commit](https://github.com/quera-team/Tracking-Lost-Staff/commit/2942f95b85acc1d81b9220b4c95ff1616db2b137) explains the missing issue path |
| [Saghi V3](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/database-design-and-flow-saghi/ERD-v3.dbml) · [Guards](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql) · [Flow review](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html) | Composite references, deferred checks, lock order and retry scenarios |
| [Fatemeh Phase 08](https://github.com/quera-team/Tracking-Lost-Staff/tree/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/Data-base-final-fatemeh) · [Rules](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/Data-base-final-fatemeh/business-rules.md) | Current 16-table design, derived availability, item history and operation receipts |
| [API contracts](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/api-contracts.md) · [Testing strategy](https://github.com/quera-team/Tracking-Lost-Staff/blob/982c0a6e737fd1eeb42a9088440b470b757dbdfc/docs/architecture/testing-strategy.md) | Endpoint payloads, response replay and required integration tests |

## 4. Comparison Matrix

| Concern | Original ERD | Shared domain / design | Fatemeh V1 | Saghi V3 | Phase 08 |
|---|---|---|---|---|---|
| Scope | 16 tables | 12 domain entities | 16 tables | 18 tables | 16 tables |
| Identifiers | Mainly bigint | UUID | UUID | UUID | UUID |
| Trip ownership | Passenger via trip | Trip optional | Required composite FK | Required composite FK | Required composite FK |
| Current owner | Case field and events | Field plus history | Open period proposed | Partial uniqueness and deferred equality | Open period and equality documented |
| Report to item | Required | Optional | Optional | Required | Required |
| Duplicate identities | Self-reference | Link reports only | Link reports | Merge, review flag and version | Merge and item events |
| Matching evidence | No dedicated table | No dedicated table | Match ID lacks FK | Case/item/match composite FK | No dedicated table |
| Availability | No explicit item status | Stored or derived | Stored | Stored with guards | Derived from root reservations |
| Delivery | Reservation end fields | Reservation and item fields | Separate delivery, independent FKs | Separate delivery, composite FK | Reservation fields |
| Request replay | Actor and key | Actor, scope and key | Per-entity keys | Actor and key, result references | Actor, operation and key, success payload |
| Audit coverage | Case events | Case events | Case and reservation events | Protected case and reservation events | Case and item events |
| AI execution | Runs and summaries | Summaries only | Summaries only | Runs, versions and generations | Runs, source hash and edit revision |

## 5. Business Invariant Verification

| Required invariant | Static assessment | Remaining proof |
|---|---|---|
| One active reservation per physical item | **Conditional.** V3 enforces one active row per ID. Phase 08 proposes uniqueness across active and delivered rows. | Confirm identity before reservation and race two aliases against the same root. Unknown real-world duplicates remain a residual risk. |
| One current owner per case | **Structurally covered in V3.** A partial index limits open periods. A deferred check compares the owner with that period. | Race claim and transfer with a former owner’s write. Verify authorization under lock. |
| Multiple reports per physical item | **Supported.** A non-unique item FK permits many reports. | Link two reports to one object and verify both codes resolve to its inventory state. |
| Historical reservations survive | **Protected in V3.** Guards block deletion and changes to terminal reservations. | Verify application privileges and parent deletion behavior. Preserve the same protections after consolidation. |
| Delivery is atomic | **Incomplete.** V3 checks delivery relationships and terminal events. Its guards alone do not require a confirmation message, case event and receipt. | Inject failure at every write and verify complete rollback. |
| Repeated cancellation cannot affect a newer hold | **Conditional.** The API targets a reservation ID. Correctness still depends on the write predicate and replay handling. | Cancel R1, reserve R2, retry R1 with old and fresh keys. R2 must remain active. |

## 6. Identified Contradictions

| Priority | Evidence and conflict | Recommended resolution and rationale |
|---|---|---|
| Critical | The API links unassigned reports. Both recent DBMLs require an item immediately. | Permit an unlinked report. This avoids creating a new physical identity merely to satisfy ingestion. |
| Critical | Business rules reject reports already linked elsewhere. V3 and Phase 08 also support merging item identities. | Keep report linking and physical reconciliation separate. A routine link request must never move inventory or rewrite history. |
| Critical | Phase 08 permits the last operator on a closed case. V3 clears the owner. The API requires current ownership for agent access. | Clear ownership and retain the last agent in history. Define a narrow receipt-replay policy so a lost response does not trigger a second delivery. |
| High | V3 uses COMPLETED and a separate delivery. Phase 08 uses DELIVERED on the reservation. | Use DELIVERED for physical handoff. One terminal outcome avoids two independently writable completion records. |
| High | The API accepts an optional trip, omits reserve reason and accepts expiry. Recent DBMLs require trip and reason and omit expiry. | Resolve all three before freezing request schemas. Valid API requests could otherwise fail at persistence or silently lose data. |
| High | API login uses email. DBML uses username. Role and state names vary across documents. Phase 08 lacks case description and priority. | Agree on one public vocabulary and preserve required request fields. This prevents incompatible frontend types and queue filters. |
| High | The API scopes keys by actor and operation. V3 uses actor and request ID and stores references. | Use scoped keys and a minimal immutable response snapshot. Reading a mutable resource later cannot reproduce the original response. |
| High | Phase 08 allows notes by both authorized agents. Shared rules restrict case access to the current owner. | Apply current-owner access pending a broader policy. Notes and driver markers must stay outside passenger and AI data. |
| Medium | README ADR-005/006/007 cover uniqueness, idempotency and delivery. The decisions file assigns those numbers to idempotency, delivery and REST/SSE. | Cite document and title until #14 reconciles numbering. Bare ADR numbers currently point reviewers to different decisions. |

## 7. Missing Constraints

These are requirements for the consolidated design. Some already exist in individual proposals.

| Boundary | Required enforcement | Failure prevented |
|---|---|---|
| Inventory | Partial unique index on `found_item_id` for `status IN ('ACTIVE','DELIVERED')`. Lock and verify the current root before insertion. | Two holds or reuse after handoff. Cancelled rows remain unrestricted. |
| Case ownership | Unique `case_id` where `ended_at IS NULL`. At commit, verify equality with the case owner and require an owner exactly in IN_PROGRESS. | Two owners or an authorization field that disagrees with history. |
| Assignment history | Require end time and reason together, end at or after start, immutable closed periods and no deletes. If backdating is allowed, exclude overlapping periods per case. | A single open row alone cannot prevent fabricated historical overlaps. |
| Passenger | Composite FK from case to trip and from reservation to case passenger. Freeze recipient and case passenger once reserved. | A valid ID from another passenger being substituted. |
| Matching | Unique case/item pair. A composite FK binds the selected match to the same case and item. Recheck CONFIRMED under lock when required. | V1’s dangling match ID and a valid match for a different object. |
| Reservation | Require ACTIVE on insert. Permit only ACTIVE to CANCELLED or DELIVERED. Require the corresponding actor, timestamp and cancellation reason, forbid opposite fields, and protect terminal rows. | Invalid terminal inserts, mixed outcomes and rewritten history. |
| Case closure | At commit, a closed case has no open assignment or active hold. DELIVERED closure requires a delivered reservation and vice versa. | Partial closure or silently stranded inventory. |
| Confirmation | Unique delivery notice and delivery event per reservation, with same-case FKs. Require both plus a durable receipt in the delivery command. | Uniqueness prevents duplicates but cannot require existence. |
| Audit | Restrict updates, deletes, truncation and cascading parent deletion for history. Record actor, time, operation and relevant IDs. | Loss of evidence through direct or indirect deletion. |

Use row checks for local state, FKs for identity, and transaction services plus deferred checks for cross-table consistency. PostgreSQL [constraint semantics](https://www.postgresql.org/docs/current/ddl-constraints.html) make row checks unsuitable for enforcing changing data in other tables.

## 8. Recommended Canonical Schema

**Proposed MVP.** Each table has an immutable UUID primary key named `id`. All `_id` columns are UUIDs. Times use `timestamptz` with UTC exchange. Versions and sequence numbers use positive `bigint`. Statuses use checked text while values are evolving. A question mark denotes a nullable or conditionally required field. The table lists business columns, excluding routine creation and update timestamps.

| Table | Core columns and references | Design rationale |
|---|---|---|
| `users` | normalized email (unique), display_name, password_hash, role, is_active | One identity for passengers and agents. Email follows the proposed login contract pending confirmation. |
| `vehicles` | vehicle_identifier?, make_model?, color? | A stable vehicle ID supports matching even when descriptive attributes coincide. |
| `trips` | passenger_id → users, vehicle_id → vehicles, started_at, ended_at?, origin?, destination? | Retains the passenger and vehicle context. End time cannot precede start. |
| `item_categories` | code (unique), title, is_active | Shared category codes make passenger and driver observations comparable. |
| `cases` | case_number (unique), passenger_id, trip_id, category_id, title, description, item_attributes JSONB, lost_at?, lost_location?, priority, status, assigned_agent_id?, requested_human_at?, closure_type?, closure_reason?, closed_at?, version, chat_version, summary_generation | Preserves the original report and separates workflow edits from changes that invalidate summaries. |
| `case_assignments` | case_id, agent_id, assigned_by_id?, assigned_at, ended_at?, end_reason?, transfer_reason? | One period per assignment preserves every handoff. |
| `messages` | case_id, sequence_no, sender_type, sender_user_id?, client_message_id?, reply_to_message_id?, reservation_id?, system_event_type?, body, delivery_state, completed_at? | Orders conversation history and ties delivery notices to their business action. |
| `internal_notes` | case_id, author_agent_id, body | Separate storage supports restricted access and excludes notes from chat prompts. |
| `case_events` | case_id, actor_type, actor_user_id?, event_type, assignment_id?, reservation_id?, message_id?, operation_id, occurred_at, metadata JSONB | Typed references make ownership and reservation history traceable without parsing arbitrary JSON. |
| `model_runs` | case_id, purpose, trigger_message_id?, response_message_id?, request_key (unique), attempt_no, status, source_version, generation?, provider?, model_name?, started_at?, first_chunk_at?, finished_at?, input_tokens?, output_tokens?, error_code? | Tracks retries, interrupted streams and late completions independently of the visible message. |
| `chat_summaries` | case_id, run_id (unique), source_version, generated_text, edited_text?, review_status, edited_by_id?, reviewed_by_id?, reviewed_at?, revision | Retains human edits and identifies stale results against the current chat version. |
| `found_items` | vehicle_id?, category_id, title, attributes JSONB, found_at, storage_location?, merged_into_id? → self, review_required, withdrawn_at?, version | Stores durable identity and eligibility. Derive availability from the canonical item’s reservations. |
| `driver_reports` | tracking_code (normalized, unique), found_item_id?, vehicle_id?, category_id?, recorded_by_agent_id, description, found_location?, private_marker?, source_reference?, found_at?, reported_at | Keeps independent observations, discovery time and source evidence even before reconciliation. |
| `case_item_matches` | case_id, found_item_id, evaluated_by_agent_id, status, reason? | Records candidate, confirmed and rejected comparisons. Record each decision change in the audit stream. |
| `item_events` | found_item_id, related_item_id?, report_id?, actor_user_id?, event_type, operation_id, occurred_at, metadata JSONB | Preserves link, correction and merge history without requiring a passenger case. |
| `reservations` | case_id, found_item_id, recipient_user_id, match_id?, status, reserved_by_id, reserved_at, reserve_reason, cancelled_by_id?, cancelled_at?, cancellation_reason?, delivered_by_id?, delivered_at?, delivery_operation_id? (unique) | One immutable identity per hold, with mutually exclusive terminal outcomes. |
| `idempotency_records` | actor_user_id, operation, request_key (text), request_hash, response_status? (smallint), response_body? (JSONB), completed_at?, expires_at? | A durable per-command result makes retries safe after response loss or worker restart. |

### Key and index design

- **Composite references.** Make each referenced tuple unique. Bind `cases(trip_id, passenger_id)` to `trips(id, passenger_id)`, `reservations(case_id, recipient_user_id)` to `cases(id, passenger_id)`, and `reservations(match_id, case_id, found_item_id)` to the corresponding match. Retain the direct case and item FKs when match is optional.
- **Conversation integrity.** Scope message replies, model inputs/outputs, summary runs and case-event references by case ID. Require human sender IDs only for human messages. Unique keys on `(case_id, sequence_no)` and human `(case_id, sender_user_id, client_message_id)` preserve ordering and intentional repeated text.
- **AI publication.** Require a successful SUMMARY run for the same case and source version. Publish only if the generation and chat version still match. Advance generation on human edits to reject an older result even if the chat is unchanged.
- **Receipts.** Enforce uniqueness on `(actor_user_id, operation, request_key)`. Use a separate stable run key for AI work because a nullable actor would weaken ordinary uniqueness. Keep audit correlation IDs independent of expiring response payloads.
- **Read paths.** Start with trips by passenger/start time, cases by passenger/update time and status/priority/creation, assignments by agent/time, reports by item, reservations by item/time and case/time, and events by parent/time/ID. These support the documented queues and timelines. Validate additional indexes against query plans before adding write overhead.

## 9. Proposed ERD Changes

The diagrams show historical cardinality. Section 7 limits simultaneous active relationships.

```mermaid
erDiagram
    USERS ||--o{ TRIPS : owns
    VEHICLES ||--o{ TRIPS : serves
    TRIPS ||--o{ CASES : contextualizes
    USERS ||--o{ CASES : reports
    ITEM_CATEGORIES ||--o{ CASES : classifies
    USERS o|--o{ CASES : handles
    CASES ||--o{ CASE_ASSIGNMENTS : records
    USERS ||--o{ CASE_ASSIGNMENTS : receives
    CASES ||--o{ INTERNAL_NOTES : contains
    CASES ||--o{ CASE_EVENTS : logs
    USERS ||--o{ IDEMPOTENCY_RECORDS : initiates
```

```mermaid
erDiagram
    FOUND_ITEMS o|--o{ DRIVER_REPORTS : identifies
    FOUND_ITEMS o|--o{ FOUND_ITEMS : absorbs
    FOUND_ITEMS ||--o{ ITEM_EVENTS : records
    DRIVER_REPORTS o|--o{ ITEM_EVENTS : concerns
    ITEM_CATEGORIES ||--o{ FOUND_ITEMS : classifies
    VEHICLES o|--o{ FOUND_ITEMS : associates
    CASES ||--o{ CASE_ITEM_MATCHES : considers
    FOUND_ITEMS ||--o{ CASE_ITEM_MATCHES : appears_in
    CASE_ITEM_MATCHES o|--o{ RESERVATIONS : supports
    CASES ||--o{ RESERVATIONS : requests
    FOUND_ITEMS ||--o{ RESERVATIONS : retains
    USERS ||--o{ RESERVATIONS : receives
```

```mermaid
erDiagram
    CASES ||--o{ MESSAGES : contains
    USERS o|--o{ MESSAGES : authors
    RESERVATIONS o|--o{ MESSAGES : announces
    CASES ||--o{ MODEL_RUNS : invokes
    MESSAGES o|--o{ MODEL_RUNS : triggers
    MESSAGES o|--o| MODEL_RUNS : receives_output
    MODEL_RUNS ||--o| CHAT_SUMMARIES : produces
    CASES ||--o{ CHAT_SUMMARIES : retains
```

**Delta from Phase 08.** Add matching history, allow pending reports, clear the owner on closure and bind confirmations to reservations. **Delta from V3.** Replace stored availability with a derived view, move delivery into the reservation, and preserve reservation transitions as typed case events with item-level correlation. This removes duplicate state while retaining an audit trail.

## 10. Alternative Design Decisions

| Decision | Preferred approach and reason | When to choose the alternative |
|---|---|---|
| Availability | Derive RESERVED or DELIVERED from reservations. Gate new holds separately on merge, withdrawal and identity review so a flag never hides a prior delivery. | Materialize status if measured queue latency warrants it and transactional consistency checks are in place. |
| Delivery | Embed one terminal handoff because the MVP currently describes one successful delivery per hold. | Retain V3’s separate delivery record for independent proof, signatures or multiple attempts. Keep its composite FK. |
| Audit | Use typed case events for reservations and item events for inventory, joined by operation ID. This avoids recording the same transition twice. | Keep separate reservation events if they require distinct retention or access rules. |
| Assignment | Maintain current owner plus protected periods as specified in the architecture decisions. This makes frequent authorization reads simple. | Derive ownership from the open period if the team prefers a single stored representation and accepts a query change. |
| Duplicate review | Record each candidate pair and decision in item events. Block the group until every conflict is resolved. | Add a dedicated pair-review table if independent pending decisions need assignment or querying. A single boolean cannot express those decisions. |

## 11. Transaction Boundaries

Use one SQLAlchemy Async session and one PostgreSQL transaction per command. READ COMMITTED is a reasonable starting point when contested rows are explicitly locked and uniqueness is enforced. Acquire the relevant locks in a [consistent order](https://www.postgresql.org/docs/current/explicit-locking.html) to reduce deadlocks.

1. Authenticate and claim the scoped command key. Compare a fingerprint of operation, target IDs and normalized body. Same key with changed input returns 409. Concurrent duplicates wait for the first outcome. Reauthorize receipt access before replay.
2. For identity work, serialize candidate discovery on a stable group such as a vehicle row when available. Lock item roots in UUID order, then reports, cases, assignments and reservations in consistent ID order as applicable. Re-read state and ownership. Restart if the discovered root or active reservation changed.
3. Apply the writes below and persist the successful receipt before commit. Roll back on any failure. Retry transient database errors only for safe commands with bounded attempts.
4. Publish SSE and start external AI work after commit. Use a transactional outbox only if notification loss is unacceptable.

| Command | Writes that must succeed together | Why |
|---|---|---|
| Create case / submit message | Verify passenger and trip, persist report, first message and event. Allocate sequence under the case lock. | Model failure cannot erase the report or duplicate a submission. |
| Claim / transfer | Check eligibility and current owner, end prior period if present, open new period, update owner and event. On claim, cancel live AI writes. | Only one agent gains authority. A late model result cannot override human takeover. |
| Link / reconcile | Validate every report before linking. Reject the entire batch on a conflicting link. For approved merges preserve the active root, retire the free source and record provenance. Reject cycles, two active roots or delivery conflicts. | Prevents partial links and preserves earlier reservation references. |
| Reserve | Require a live, reviewed root, eligible owned case, fixed recipient and applicable match. Insert ACTIVE and record the event. | A competing hold must lose even if both users previously saw availability. |
| Cancel / close without delivery | Transition only the specified ACTIVE reservation with actor, time and nonblank reason. On closure also terminate assignment and record outcome. Recheck even an initially absent hold. | An old command cannot release a replacement hold or leave a closed case reserved. |
| Deliver | Verify current owner and recipient, transition ACTIVE to DELIVERED, close the case, clear ownership, end assignment, append event, create one system confirmation and save receipt. | A lost response can be recovered without a second handoff or notice. |

**State transitions.** A case moves from AI_ACTIVE to WAITING_FOR_AGENT on request, then IN_PROGRESS on claim and CLOSED on final disposition. Transfer preserves IN_PROGRESS. A reservation moves once from ACTIVE to CANCELLED or DELIVERED. A subsequent hold receives a fresh ID. Cancellation alone leaves the case open.

## 12. Concurrency and Failure Scenarios

Run these acceptance tests on a disposable PostgreSQL instance using independent connections and synchronized starts. Inspect committed rows as well as HTTP responses because a conflict response alone cannot establish database integrity.

| Test | Setup or injected fault | Expected evidence |
|---|---|---|
| T01 | Two agents claim one case | One success, one 409, one open period and one claim event |
| T02 | Two passengers’ cases compete through F-71 and F-82 linked to one root | One hold and one winner. Both codes show the same state. The losing case stays open |
| T03 | Two agents link overlapping report sets to different items | Losing batch changes no rows. Original report codes survive |
| T04 | Merge races reservation while an alias is displayed | No new hold on a retired ID. Conflicting active roots require review |
| T05 | Cancel R1, create R2, retry R1 with identical and fresh keys | Authorized replay or stable conflict. R2 stays active and no extra cancellation event appears |
| T06 | Cancel and deliver the same hold concurrently | Exactly one terminal outcome. Only delivery creates a delivery notice |
| T07 | Transfer races a former owner’s delivery | Operations serialize. A transfer that commits first invalidates the old owner’s command |
| T08 | Close an initially unreserved case while a new hold is submitted | No committed closed case contains an active reservation |
| T09 | Fail after each delivery write, including the receipt | No partial state. Original assignment and active hold remain intact |
| T10 | Lose the HTTP response after delivery, restart and retry | One delivery, one confirmation and one receipt. Replay exposes only permitted fields |
| T11 | Change target under the same scoped key or submit a foreign passenger’s trip | Changed input conflicts. Unauthorized passenger access reveals no foreign data |
| T12 | AI fails after initial commit or completes after claim or summary edit | Passenger text survives. Late output cannot replace a human decision |
| T13 | Attempt direct duplicate inserts, terminal edits and history deletes under the application role | Database rejects each prohibited write, including attempts outside the normal service path |

## 13. Unresolved Product Decisions

The table describes defaults for discussion. Each affects a constraint, endpoint or authorization rule.

| Decision owner | Question | Proposed default and consequence |
|---|---|---|
| PM and Team B | Can a case cover several objects, successful deliveries or reopening? | One object per case, multiple cases per trip, no reopening. If approved, allow at most one ACTIVE or DELIVERED reservation per case with a second partial unique index. Multiple objects would require case lines and different closure rules. |
| PM and Team C | Who confirms physical identity and how are reports without vehicle IDs handled? | Require explicit agent confirmation. Quarantine ambiguous reports until reviewed because automatic similarity cannot establish identity. |
| Teams B and C | Is a confirmed match and reserve reason mandatory? | Require both for traceability if #12 adds them or defines how the server derives them. Then make match_id mandatory. |
| PM and Team C | Does a hold expire, and who can cancel? | Current owner only, no automatic expiry until TTL and worker behavior are defined. Otherwise a background job could release an active hold incorrectly. |
| PM and Team B | Can passengers close cases before assignment? | Permit only if approved and still unassigned under lock. A successful claim must invalidate the earlier view. |
| PM and Team C | Is physical handoff sufficient, or is proof required? | Use a single recorded handoff unless evidence has an independent lifecycle. This determines whether the delivery table is needed. |
| Team A and PM | Is a trip mandatory? Which login and refresh mechanism applies? | Follow trip selection and email login provisionally. Add session storage only if revocation or refresh rotation needs durable state. |
| Security and PM | What can a former owner replay, and for how long? | Authorize a minimal receipt for the original actor, never the full case by default. Agree on retention and preserve a unique delivery reference beyond response expiry. |
| Teams B and C | Are durable notifications and multiple simultaneous AI turns required? | Prefer post-commit updates and one live chat turn per case for predictable ordering. Stronger delivery guarantees require an outbox and consumer deduplication. |

## 14. Cross-Team Dependencies

| Handoff | Decision needed | Why it matters |
|---|---|---|
| [#12 · API contracts](https://github.com/quera-team/Tracking-Lost-Staff/issues/12) | Align email, role names, case states, trip requirement, report fields, match, reason, expiry and replay payloads. | Prevents a valid API request from failing a database constraint. |
| [#13 · Security and concurrency](https://github.com/quera-team/Tracking-Lost-Staff/issues/13) | Review identity grouping, lock order, post-transfer permissions, replay scope and audit privileges against T01–T13. | These guarantees extend beyond the ERD. |
| [#14 · Cross-architecture review](https://github.com/quera-team/Tracking-Lost-Staff/issues/14) | Reconcile ADR numbering, lifecycle terms and ownership across README, API and domain documents. | Gives all teams one interpretation of the same workflow. |
| [#15 · Consolidation](https://github.com/quera-team/Tracking-Lost-Staff/issues/15) | Record decisions from §13, obtain team agreement and PM approval, then publish the canonical ERD, dictionary and API contracts together. | Prevents parallel implementation against competing proposals. |

## 15. Verification and Limitations

Static review covered 36 declared DBML relationships in Fatemeh V1, 46 in Saghi V3 and 38 in Phase 08. The comparison found no mismatched base column types across those 120 declarations. This check covers declared references only. It cannot establish missing keys, valid generated DDL, authorization or race safety.

The historical proposal was reviewed separately from the current revision. The original assignment PDF was not independently revalidated. No PostgreSQL instance was initialized, no migration was generated and no runtime test was executed. Section 12 defines pending tests. No repository files or application code were changed.

*Prepared with OpenAI Codex assistance for human architecture review.*

## 16. Final Recommendation

**Accept the review for consolidation. Defer schema approval** until the team resolves physical identity, case cardinality, delivery evidence and receipt authorization. Those decisions change the keys and transaction contract. Record the remaining defaults explicitly in #15 so the frontend and backend implement the same behavior.

After implementation, require PostgreSQL evidence for all six invariants before claiming runtime correctness. The decisive demonstration is two agents reserving through different reports for one object, followed by cancellation, re-reservation and a delayed retry that leaves the new hold intact.

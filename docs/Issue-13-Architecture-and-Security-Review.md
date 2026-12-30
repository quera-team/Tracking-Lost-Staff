# Architecture and Security Review — GitHub Issue #13

## Scope, evidence, and assumptions

**Verified facts**
- Issue #13 is titled **“Security and Concurrency Auditor.”** Its body/comment requests analysis of 12 security and concurrency areas and explicitly says **“Do not modify files”** and **“Do not report speculative problems as confirmed bugs.”**
- The repository has **no application implementation**: `backend/` and `frontend/` contain only `AGENTS.md`. There are no models, migrations, services, routes, or tests.
- The architecture documents under `docs/architecture/` are proposals awaiting review. Issue #15 is open to consolidate an approved canonical database schema and API contract.
- Competing schema proposals exist:
  - the proposal documents in `docs/architecture/` (`domain-model.md`, `database-design.md`, `business-rules.md`, `api-contracts.md`, `architecture-decisions.md`, `testing-strategy.md`);
  - `docs/architecture/Data-base-final-fatemeh/`;
  - `docs/architecture/database-design-and-flow-saghi/`;
  - `docs/architecture/database_schema.md` is deleted in the current uncommitted working tree; if restored from history, its `bigint` schema conflicts with all UUID proposals.
- No application files were modified for this review.

**Assumption**
- “Proposed implementation” means the architecture proposals in `docs/architecture/` and `README.md`. If implementation exists elsewhere, runtime behavior was not verifiable here.

**Consequence**
- Findings below are **verified gaps, contradictions, or risks in the proposed architecture**, not confirmed runtime bugs.

---

# Part A — Architecture Review

## 1. Logical domain model

**Verified facts**
- Canonical entities: `User`, `Trip`, `Case`, `CaseAssignment`, `Message`, `InternalNote`, `FoundItem`, `DriverReport`, `Reservation`, `CaseEvent`, `ChatSummary`, `IdempotencyRecord`.
- Alternate proposals add `Vehicle`, `Driver`, `llm_runs`/`model_runs`, `deliveries`, `item_events`, `case_item_matches`, `item_categories`, `requests`/`operation_requests`.
- Status values and role names differ across proposals.

**Problems**
- No single canonical model. Role vocabulary differs (`SUPPORT_AGENT` vs `OPERATOR`), case statuses differ (`OPEN/WAITING_FOR_AGENT/...` vs `AI_ACTIVE/WAITING_FOR_OPERATOR/...`), and reservation completion differs (`DELIVERED` vs `COMPLETED`/separate delivery table).
- **Missing canonical AI run/turn entity.** Business rules require unique AI turn keys, cancellation on human claim, and no partial completed message, but the canonical model does not persist AI attempts/states.
- **Case ownership has two sources:** `Case.assigned_agent_id` and active `CaseAssignment`; no defined invariant guarantees they agree.
- **Delivery representation is incomplete:** canonical model has delivery fields on `FoundItem`/`Reservation` but no clearly defined immutable delivery record or active-assignment closure.
- **Item/report merge models conflict:** canonical links reports to a canonical item; Fatemeh attaches every report to items and merges items via `merged_into_id`; Saghi adds root resolution and merge review.
- **Message ordering is underspecified:** canonical uses `(case_id, created_at, id)`; alternates add per-case sequence numbers.
- **ChatSummary lifecycle incomplete:** statuses, edit/review workflow, and computed versus stored stale state are unresolved.
- **Driver identity is unmodeled canonically**, while Issue #13 requires driver-private information protection. Whether driver identity/contact is stored is unresolved.

## 2. Database relationships

**Verified facts**
- Canonical database design proposes partial unique indexes for one open assignment per case and one active reservation per found item, plus unique normalized email, unique tracking code, unique human message key, and unique `(scope, actor_user_id, key)` idempotency record.
- PostgreSQL is declared the invariant authority; migrations are to own constraints.
- No migrations or SQLAlchemy models exist.

**Problems**
- Legacy schema documentation conflicts with all UUID proposals.
- Cross-tenant integrity is weak: canonical says case passenger must equal trip passenger “in service and, if desired” by composite FK. Alternate proposals enforce `(trip_id, passenger_id) → trips(id, passenger_id)`.
- `trip_id` nullability conflicts: optional in canonical API/domain, non-null in alternate schemas.
- Denormalized `FoundItem.status` and `Case.assigned_agent_id` lack concrete canonical database guards/triggers.
- Idempotency uniqueness can fail for system actors when `actor_user_id` is nullable because PostgreSQL treats NULLs as distinct.
- Missing/incomplete guards:
  - no canonical unique active AI run/turn;
  - no concrete DB guarantee preventing an active reservation for a delivered/withdrawn item when inserted directly;
  - no unique linkage for system delivery confirmation messages;
  - one active reservation per case is only proposed in alternates;
  - canonical lacks concrete check constraints for assignment release coherence, message sender fields, reservation cancellation/delivery field coherence, case closure fields, and append-only history;
  - `CaseEvent.payload` is described as schema-versioned but has no schema-version column.
- FK delete actions are not enumerated.
- Normalized tracking-code uniqueness is described in prose but no normalized column/expression index is defined.

## 3. API contracts

**Verified facts**
- `api-contracts.md` defines common error envelope, some common schemas, endpoint proposals, idempotency contract, and authorization policy.
- Idempotency is required for case creation, support request, claim/transfer, merge, reservation, cancellation, delivery. Messages use `client_message_id`.

**Problems**
- Referenced schemas `CaseDetail`, `TripSummary`, `UserPublic`, `InternalNote`, `DriverReport`, and `CaseEventPublic` are undefined.
- Enum mismatch: DB message state includes `CANCELLED`; API `Message` lists only `PENDING|COMPLETED|FAILED`.
- `GET /cases/{id}/ai-stream` with optional turn key is ambiguous as to whether it initiates or joins generation; no turn-creation command or unique run key is defined.
- SSE contract lacks explicit reconnect/resume (`Last-Event-ID` or equivalent), multi-tab behavior, terminal-state mapping, authorization revalidation boundaries, and event schema versioning.
- Missing non-AI real-time update contract despite two-second visibility requirement in `README.md`; ADR-007 leaves this open.
- No version/optimistic-concurrency contract despite domain `Case.version` and `FoundItem.version` and frontend stale-response requirement.
- Idempotency coverage inconsistent for notes, found-item creation, driver-report creation, case PATCH, and summary edits/reviews.
- Driver-report endpoint omits `Idempotency-Key` in the request row but its policy column references “when idempotency key matches.”
- Missing endpoints/workflows: chat-summary generate/list/edit/approve/reject; DriverReport list/get; AI turn status/control; logout; agent internal-note read.
- Transfer has no supervisor role definition or target-agent active/role validation. Claim eligibility, closed-case behavior, and same-agent retry behavior are unspecified.
- Reservation/delivery preconditions mostly reside in business rules rather than endpoint contract.
- AI failure semantics do not cleanly separate pre-stream HTTP `503 AI_UNAVAILABLE` from midstream SSE `failed`.

## 4. Transaction boundaries

**Verified facts**
- Canonical design requires single transactions for:
  - case creation + initial message + event, with AI invoked after commit;
  - claim/transfer + assignment + case owner + event + idempotency;
  - reservation + item state + event + idempotency;
  - cancellation + item state + event + idempotency;
  - merge with deterministic report locking;
  - delivery + reservation/item/case/event/confirmation/idempotency.
- External calls/notifications are required after commit or via outbox.

**Problems**
- Agent authorization is not explicitly tied to the write transaction/lock; check-then-act can race transfer.
- AI finalization can race with human claim; no canonical transaction cancels active runs on claim and guards late finalization.
- Delivery steps omit explicitly closing active `CaseAssignment`.
- Closing without delivery does not define active-reservation handling.
- Concurrent same-idempotency-key handling and in-progress record recovery are undefined.
- No documented global lock order across reserve/cancel/deliver/merge/transfer/AI finalization.
- Expiry worker transaction/crash recovery unspecified if expiry exists.
- Notification delivery guarantee unresolved (post-commit SSE vs transactional outbox).

## 5. Authorization requirements

**Verified facts**
- Requirements state JWT auth, password hashing, backend authorization, service/query-layer object authorization, `404` for cross-passenger access, current case ownership for agent operations, no passenger internal-note endpoint, and active-account/role validation each request.
- SSE ownership must be revalidated at connection and safe boundaries.

**Problems**
- JWT details unresolved: algorithm, claims, expiry, key rotation, refresh rotation/revocation, logout, deactivation checks, recovery, rate limits.
- Idempotency replay can bypass current authorization if stored response returned without reauthorization.
- Agent write authorization needs lock/conditional semantics, not only initial check.
- Internal-note permissions conflict: canonical current-owner-only vs alternate any-authorized-agent policy.
- Event/summary visibility undefined (`CaseEventPublic`, `ChatSummary`).
- Transfer target validation missing.
- Queue/pre-claim visibility incomplete.
- SSE “safe boundaries” undefined for assignment change, deactivation, closure.
- Driver private-field classification and AI context allow-list incomplete.
- Password hashing algorithm and sensitive logging rules not concretely specified.

## 6. Concurrency risks

**Verified facts**
- Partial unique indexes for one open assignment and one active reservation are proposed.
- Claim is compare-and-set; reservation locks item row.
- Testing strategy requires real PostgreSQL barrier tests for claim, reservation, cancel/deliver, merge, message retry, and transfer-vs-mutation.

**Problems**
- Claim-vs-claim and reservation-vs-reservation addressed; transfer/claim versus arbitrary agent mutations not fully guarded by canonical transaction design.
- AI finalization vs human claim not guarded.
- Cancel vs delivery needs lock order and terminal-state check.
- Concurrent report merges need deterministic lock order.
- Concurrent message ordering/pagination needs sequence/order contract.
- Concurrent same idempotency key needs deterministic winner/result handling.
- Deadlock risk across item/case/reservation/report/assignment locks.
- Expiry worker races with active reservation/cancel/delivery.
- Stale frontend responses not solvable without version/conditional-write contract.

## 7. Idempotency requirements

**Verified facts**
- ADR-005 requires durable DB-backed scoped idempotency.
- Same key/same normalized request returns original status/body; different request returns `409 IDEMPOTENCY_KEY_REUSED`.
- Retention duration explicitly unresolved.

**Problems**
- Coverage incomplete for notes, found-item creation, driver-report creation, PATCH, summary edits/reviews.
- Nullable system actor invalidates uniqueness.
- In-progress/completion crash recovery undefined.
- Replay reauthorization not defined.
- Request hash normalization undefined.
- Entity-level keys and ledger can diverge (`Reservation.idempotency_key`, `CaseAssignment.idempotency_key`, `IdempotencyRecord`).
- Delivery confirmation uniqueness depends on transaction/unique command linkage.
- AI turns require independent turn/request key because system/AI messages lack human `sender_user_id`.

## 8. Failure handling

**Verified facts**
- Rules require: persist passenger report/message before AI, preserve messages on AI failure, never save partial AI output as completed, rollback delivery on pre-commit failure, return prior result on response-loss retry, no external calls in transaction, bounded retry for safe idempotent commands, restart/idempotency tests.

**Problems**
- No canonical startup recovery policy for pending/abandoned AI runs/messages; auto-resend risks duplicates.
- SSE disconnect/task cancellation policy undefined.
- Notification durability unresolved.
- Pre-stream vs midstream AI failure needs distinct HTTP/SSE semantics.
- Idempotency crash recovery missing.
- Expiry worker crash/selection recovery missing.
- Safe error/conflict contents not defined; risk of leaking private data.

## 9. Testing requirements

**Verified facts**
- Testing strategy requires PostgreSQL integration tests, real connections/barriers for concurrency, offline deterministic AI fakes, rollback/injected-failure tests, response-loss retry, restart idempotency, expiry worker duplicate/crash tests.

**Missing coverage**
- JWT/auth: expired/tampered/wrong-alg, inactive user, role change, refresh replay/revocation, logout, generic login errors, rate limiting.
- Privacy across all DTOs/endpoints/events/errors/logs and AI provider inputs.
- Direct SQL negative tests for contradictions, delivered/withdrawn reservations, append-only history, system-actor idempotency, cross-tenant composite FKs.
- Concurrent idempotency same/different key, system actor, replay after authorization loss.
- AI run recovery: restart mid-stream, claim vs finalization, duplicate worker, SSE disconnect.
- SSE reconnect, multi-tab, four simultaneous sessions, midstream authorization loss.
- Optimistic-concurrency/stale-response tests.
- Delivery assignment-closure and closure-without-delivery reservation tests.
- Multi-command lock-order/deadlock tests.
- API schema/enum contract snapshots.

---

# Report — Problems, Missing Requirements, Design, Alternatives, Decisions

## Problems

### Critical
1. No approved canonical model; conflicting schemas/APIs and Issue #15 still open.
2. Canonical model lacks AI run/turn persistence and claim/finalization concurrency rules.
3. Agent ownership validation not clearly coupled to locks/transaction boundaries for every mutation.
4. API references undefined schemas and omits required workflows (summaries, complete streaming, versioning).
5. Delivery transaction omits explicit active-assignment closure and closure-without-delivery reservation handling.

### High
1. Idempotency system-actor nullability, coverage, concurrent claim, crash recovery, replay authorization gaps.
2. Incomplete database guards for denormalized state, cross-tenant FKs, delivered-item reservation prevention, active AI runs, append-only history.
3. Status/enum conflicts across DB and API.
4. Conflicting report/item merge models.
5. No API version/optimistic-concurrency or non-AI real-time contract.
6. Startup recovery and SSE interruption semantics non-deterministic.
7. Missing auth/privacy/concurrency/constraint tests.

## Missing requirements
Relative to existing docs and Issue #13/#12 scope:
- One canonical entity/enum vocabulary.
- AI run/turn entity and lifecycle with unique active guard.
- Durable idempotency claim/completion protocol and non-null system actor representation.
- Complete referenced request/response schemas.
- Chat-summary endpoints and review/stale lifecycle.
- Explicit SSE schemas, reconnection, multi-tab, authorization revalidation.
- API representation of cancelled turns.
- Transfer target validation and exact claim eligibility.
- Version/ETag or expected-version contract for mutable resources.
- Defined global transaction/lock order.
- Database-level status/assignment/reservation consistency guards.
- Deterministic startup recovery for abandoned AI work.
- Concrete driver-private field classification and AI prompt allow-list.
- Delivery semantics: assignment closure, recipient verification, unique confirmation.

## Recommended design
1. **Freeze one canonical schema/API** and resolve Issue #15; mark superseded proposals clearly.
2. **Add durable AI run/turn entity** with case/message links, unique request key, active/terminal states, cancellation reason, one-live-run partial unique index; cancel runs atomically on successful human assignment; guard finalization using run state and case ownership/status.
3. **Enforce ownership invariants in PostgreSQL:**
   - composite FK `cases(trip_id, passenger_id) → trips(id, passenger_id)`;
   - trigger/deferred invariant tying active assignment to `Case.assigned_agent_id`;
   - partial unique active assignment and active reservation indexes;
   - checks/triggers for item status/reservation coherence, delivered/withdrawn reservation prevention, closure fields, reservation lifecycle fields, append-only history;
   - non-null idempotency actor key; unique message/turn/delivery keys.
4. **Define one lock order** (e.g., canonical item roots sorted by ID → cases → reservations → reports/assignments) for reserve/cancel/deliver/merge/transfer; revalidate agent ownership under the same lock/conditional update writing the change.
5. **Use one authoritative idempotency ledger:** non-null actor key including system actor, unique scope/operation/key, normalized request hash, atomic write with business operation, concurrent collision handling, replay reauthorization, explicit retention/coverage.
6. **Complete API contracts:** define all schemas and unify enums; clarify or replace GET-triggered AI generation with explicit idempotent turn/stream contract; define SSE reconnect/multi-tab/terminal states; add missing summary/note/report surfaces; expose versions and conditional-write conflict semantics; define non-AI real-time behavior.
7. **Enforce privacy through DTO allow-lists and AI context projector:** never serialize ORM models; exclude notes/private driver data/agent-only events from passenger/AI contexts; redact logs/errors.
8. **Add startup reconciliation:** fail/cancel abandoned AI runs/messages atomically before accepting traffic or use leases; never auto-resend completed/partial output; keep idempotency durable.
9. **Expand tests** for PostgreSQL negative constraints, concurrent idempotency, transfer-vs-all-mutations, AI claim/finalization races, restart recovery, SSE reconnect, auth lifecycle, privacy in prompts/responses, and optimistic concurrency.

## Alternatives

| Decision | Recommended | Alternative | Trade-off |
|---|---|---|---|
| Canonical schema | Freeze canonical model and archive others | Choose per module | Risks broken FKs/duplicate concepts |
| Item/report merge | Link reports to canonical item unless root aliasing required | `merged_into` root chains | Aliases need root resolution, cycle checks, alias-rejection guards |
| Item status | Stored denormalized status with transactional/trigger guarantees | Compute from reservations | Removes dual-write but complicates filtering/locking |
| Idempotency | Single durable ledger with non-null actor/operation scope | Per-entity keys plus ledger | Multiple mechanisms risk divergence |
| AI trigger | Explicit idempotent turn creation + join/stream | GET stream with server-selected turn | GET simpler but side-effect/prefetch/multi-tab hazards |
| Delivery model | Reservation/item delivery state plus immutable unique delivery linkage | Separate `deliveries` table | Explicit/auditable but duplicates state unless constrained |
| Concurrency | Read committed + explicit locks + partial unique indexes + bounded retries | Serializable all requests | Simpler conceptually but broader retry/error behavior |

## Unresolved decisions
1. Which DB/API proposal is canonical?
2. Exact case status enum/transitions; `OPEN` meaning; reopen policy.
3. Whether `trip_id` is mandatory.
4. Link-only report association vs item-root merging.
5. Whether one case may have multiple active reservations.
6. Reservation expiry/TTL and whether passengers can cancel.
7. Delivery definition, proof/recipient capture, representation.
8. Assignment closure on case close/delivery; closure-without-delivery reservation handling.
9. Internal-note read/write permissions.
10. Whether driver identity/contact is stored and which fields are private.
11. JWT details, refresh/logout/revocation, password policy, recovery, rate limits.
12. AI provider/model/retention/prompt policy and summary generation mode.
13. Non-AI real-time updates and outbox requirement.
14. Idempotency retention and exact write coverage.
15. Startup recovery for abandoned AI runs/messages and SSE disconnect policy.
16. Supervisor/admin role and assignment override.
17. Data retention/deletion and audit immutability.
18. Pagination/filtering/reporting requirements and frontend stale-response behavior.

---

# Part B — Security and Concurrency Issue Analysis

## 1. JWT authentication
**Status:** Verified proposal gap; no code implementation exists.
- **Failure scenario:** Stolen/expired/revoked token accepted; deactivated user retains access; refresh replay; user enumeration; weak algorithm/key permits forgery.
- **Root cause:** JWT required, but algorithm/claims/expiry/key rotation/refresh revocation/logout/active-account validation unresolved.
- **Required protection:** Strict algorithm allowlist; signature/issuer/audience/expiry checks; short-lived token; refresh rotation/revocation; current active/role checks; generic login errors; rate limiting; modern password hashing; HTTPS; no tokens/secrets in logs.
- **Database-level protection:** `users.is_active`, `role`, `password_hash`; if sessions persisted, durable token/session table or token version with hashed identifiers and expiry/revocation timestamps.
- **API-level protection:** Bearer dependency; `401` for invalid/expired tokens; generic login failure; refresh rotation/revocation; logout if sessions persisted; never trust role/user identity from body.
- **Automated test:** Expired/tampered/wrong-alg/wrong-issuer tokens; inactive user; role change; refresh replay/revocation; logout; enumeration; rate limit; log/error redaction.

## 2. Passenger object-level authorization
**Status:** Verified proposal gap.
- **Failure scenario:** Passenger A uses B’s UUIDs for trip/case/message/event/stream; case creation with another passenger’s trip; replay exposes data after access change.
- **Root cause:** Ownership policy documented, but some schemas/endpoints incomplete, SSE revalidation boundaries undefined, canonical case-trip composite FK optional.
- **Required protection:** Scope every passenger query by authenticated `passenger_id`; `404` foreign resources; no client-supplied passenger ID trust; service/query-layer authorization; reauthorize replay; UUIDs not authorization.
- **Database-level protection:** Composite unique `trips(id, passenger_id)` and FK `cases(trip_id, passenger_id) → trips(id, passenger_id)`; ownership indexes; optional RLS.
- **API-level protection:** Ownership checks on trips/cases/messages/events/SSE/creation; `404`; DTO allow-lists; no passenger IDs from body.
- **Automated test:** Cross-passenger access to all endpoints/SSE/events returns `404` no data; foreign trip rejected; replay after access loss denied.

## 3. Agent ownership validation
**Status:** Verified proposal gap; concurrency lock semantics incomplete.
- **Failure scenario:** Agent A checks ownership, B transfers, A mutation commits; former owner retains access via stale UI; claim closed case; transfer to inactive/non-agent.
- **Root cause:** Current ownership required, but not every mutation inside lock/conditional update; `Case.assigned_agent_id` and `CaseAssignment` can diverge; target/same-agent rules unclear.
- **Required protection:** Role + active + current assignment under same lock/conditional write; atomic claim/transfer updating assignment/owner/event/idempotency; validate target; SSE revalidation.
- **Database-level protection:** Partial unique `case_assignments(case_id) WHERE released_at IS NULL`; trigger/constraint tying active assignment to `cases.assigned_agent_id`; locks; append-only events.
- **API-level protection:** Claim CAS `409 CASE_ALREADY_CLAIMED`; transfer current-owner check; idempotency keys; explicit same-agent/closed-case/target-agent behavior; ownership recheck every mutation.
- **Automated test:** Concurrent claims one winner/no duplicate events; transfer racing all mutations rejects stale owner; former owner loses access; inactive target rejected; concurrent same-key claim safe.

## 4. Internal note privacy
**Status:** Verified proposal gap; alternate policies conflict.
- **Failure scenario:** Note appears in passenger response/event/error/log/AI prompt; unauthorized agent/former owner accesses notes.
- **Root cause:** Current-owner-only/excluded from passenger/AI required canonically, but read endpoints, DTO allow-lists, agent read policy incomplete; alternates allow any authorized agent write.
- **Required protection:** Separate agent-only DTOs; never serialize ORM; no passenger note endpoint/field; AI context excludes notes; redact logs/errors; enforce chosen policy.
- **Database-level protection:** Dedicated `internal_notes`; no passenger view; no note text in event JSON; append-only/no edit-delete unless approved.
- **API-level protection:** Create endpoint restricted by policy; define authorized read/list; passenger DTOs omit note fields/content.
- **Automated test:** Passenger responses never contain notes; AI prompt capture asserts absent; unauthorized/former agent rejected; events omit note bodies; logs/errors redacted.

## 5. Driver private information
**Status:** Verified proposal gap; driver model unresolved.
- **Failure scenario:** Passenger/AI sees driver name/mobile/contact/source/private marker; logs/errors echo private values.
- **Root cause:** Passenger/AI exposure prohibited, but canonical lacks Driver entity and agent DriverReport schema; alternates disagree on private fields/storage.
- **Required protection:** Classify fields public/support-only/private; separate DTOs; exclude from AI; redact logs/errors; if driver identity stored define access/retention while retaining authorized provenance.
- **Database-level protection:** Separate private provenance from public projections; access-controlled agent queries/views; no passenger query path.
- **API-level protection:** Passenger `FoundItemSummary`/case/event exclude private fields; authorized agent DriverReport DTO; safe error/conflict payloads; AI allow-list.
- **Automated test:** Passenger schema snapshots exclude private fields; AI prompt capture allowed-only; merge preserves provenance for agents only; logs/errors clean.

## 6. AI prompt data isolation
**Status:** Verified proposal gap; canonical AI run/context model missing.
- **Failure scenario:** Prompt includes notes, private driver data, agent-only events, or another case’s messages; prompt injection out-of-scope access; late AI reply after claim; partial output completed; retention undefined.
- **Root cause:** Allow-listed context in prose but no explicit context contract/field allow-list/AI run entity/cancellation-finalization CAS/retention.
- **Required protection:** Case-scoped context projector with allow-listed fields/sender types; exclude notes/private driver/agent-only events/other cases; AI provider no persistence/auth authority; persist run state; cancel live run on assignment; finalization verifies run live/case eligible; model I/O outside DB tx; retention policy.
- **Database-level protection:** Durable AI run table with case/message links, unique request key, state/timestamps/cancellation; composite case-scoped message FKs; partial unique live-run index; atomic cancellation.
- **API-level protection:** Internal AI command path; no arbitrary client context/case IDs; SSE schema; pre-stream `503` vs terminal `failed`; completed message only after success; stream ownership revalidation.
- **Automated test:** Fake provider prompt capture asserts no notes/private-driver/other-case data; AI failure preserves message; claim cancels run/block late finalization; timeout/malformed/cancel/disconnect deterministic; offline.

## 7. Concurrent case assignment
**Status:** Verified proposal gap.
- **Failure scenario:** Two agents claim; duplicate assignments/events; transfer races claim; loser partial state; AI completes after claim; old owner mutates after transfer.
- **Root cause:** CAS/partial index described, but full transaction/lock semantics for all competing ops, owner consistency, atomic AI cancellation missing.
- **Required protection:** Lock/conditional case update; validate eligibility/role/active; atomically release old, insert new, update owner, append event, store idempotency; cancel AI; idempotent replay.
- **Database-level protection:** Partial unique open assignment index; owner/assignment consistency guard; scoped unique idempotency; row locks; append-only events; timestamp/reason checks.
- **API-level protection:** Claim CAS `409 CASE_ALREADY_CLAIMED`; transfer current-owner; idempotency keys; explicit same-agent/closed-case outcomes; ownership recheck every mutation.
- **Automated test:** Real PG barrier many-claim race one owner/success/no duplicate events; claim-vs-transfer; transfer-vs-mutations; concurrent same-key; DB assertions.

## 8. Concurrent reservations
**Status:** Verified proposal gap; DB state consistency incomplete.
- **Failure scenario:** Two agents reserve one item; delivered/withdrawn gets active reservation; status inconsistent; cancel/delivery race; retry duplicates; alias evades uniqueness.
- **Root cause:** Partial unique index/row lock intended, but canonical lacks concrete triggers/checks for contradictory item state; denormalized status; case-level active uniqueness/expiry/root alias unresolved.
- **Required protection:** Single transaction locks canonical item, verifies availability/case/agent/recipient, inserts reservation, updates item/event/idempotency; same lock order for cancel/deliver/expiry; delivered/withdrawn never reservable.
- **Database-level protection:** Partial unique `reservations(found_item_id) WHERE status='ACTIVE'`; reservation field checks; trigger/constraint preventing active reservation for unavailable/delivered/withdrawn/contradictory status; composite FKs; optional active-per-case if approved.
- **API-level protection:** Current case owner; idempotency key; stable `409 ITEM_UNAVAILABLE`/conflict; no client availability trust; cancellation reason; explicit expiry/eligibility/recipient rules.
- **Automated test:** Concurrent reservations one active reservation/item `RESERVED`; same-key requests one row/result; direct SQL negative tests; cancel-vs-deliver one terminal; expiry duplicate safety; rollback loser clean.

## 9. Idempotency
**Status:** Verified proposal gaps and schema/API inconsistency.
- **Failure scenario:** Retried write duplicates message/note/report/item/reservation/cancel/delivery; lost response duplicate effect; system actor null uniqueness failure; same key/different payload wrong action; former actor replay after auth loss; crash leaves stuck record.
- **Root cause:** Inconsistent coverage; nullable `actor_user_id`; in-progress/completion recovery/hash normalization/replay auth/entity-key vs ledger authority undefined; driver-report endpoint contradiction.
- **Required protection:** One authoritative durable ledger; non-null actor key incl system; actor+operation scope; normalized hash; atomic business-result persistence; concurrent collision handling; replay reauth; retention/coverage.
- **Database-level protection:** Unique non-null `(scope, actor_key, operation, key)`; hash/status/response reference; transactionally written; unique client message/AI turn/delivery linkage; explicit in-progress state if two-phase.
- **API-level protection:** Required header on approved retryable writes; same key/same normalized request original; different request `409 IDEMPOTENCY_KEY_REUSED`; duplicate message persisted message; replay after auth; retention documented.
- **Automated test:** Replay/conflict/scope isolation; concurrent same-key; response-loss after commit; restart retry; replay after auth loss; system actor; hash normalization; no duplicate delivery confirmation.

## 10. Atomic delivery
**Status:** Verified proposal gap; transaction intent documented, details incomplete.
- **Failure scenario:** Partial delivery after failure; lost response duplicate confirmation; former owner delivers; cancel/deliver both succeed; delivered item reserved again; closed case open assignment.
- **Root cause:** Core transaction described, but assignment closure omitted canonically, unique system confirmation linkage undefined, delivery definition/recipient proof unresolved.
- **Required protection:** Single tx locks item/case/reservation in documented order; revalidates current owner and case=reservation recipient; marks reservation/item delivered; closes/resolves case per approved lifecycle; closes active assignment; appends event; inserts exactly one confirmation; stores idempotency; no external call in tx.
- **Database-level protection:** Reservation checks; partial unique active reservation; unique delivery record or delivery/confirmation command key; composite reservation-case-item FK; consistency triggers delivered item/reservation/case/assignment; append-only history.
- **API-level protection:** Current case owner + idempotency key; returns reservation/item/case/confirmation; stable conflict for invalid terminal/different command; replay after reauth.
- **Automated test:** Injected failure at each write rollback all; cancel-vs-deliver one outcome; same-key retry/lost response one confirmation; different-key delivered conflict; former-owner race rejected; DB negative tests; all related rows consistent.

## 11. Server restart and recovery
**Status:** Verified proposal gap; restart tests required but no canonical recovery model.
- **Failure scenario:** Crash mid-stream leaves partial/pending/auto-resend; retry after commit/response loss duplicates; multiple workers process same turn/expiry; stuck idempotency; SSE reconnect duplicates completion.
- **Root cause:** Canonical lacks durable AI run/attempt state, startup reconciliation, lease/recovery, SSE resume semantics; alternates propose abandoned-run handling.
- **Required protection:** Durable run/message/idempotency state; model I/O outside tx; unique request/turn keys; startup reconciliation fails/cancels abandoned work before traffic or uses leases; never auto-resend partial/completed; transactional expiry; SSE reconnect by persisted IDs no duplicate generation.
- **Database-level protection:** Durable idempotency ledger; AI run table unique request key/message FKs/state/timestamps/lease/owner; partial unique live run; message state checks; transactional transitions; optional outbox; atomic expiry selection/update.
- **API-level protection:** SSE reconnect contract (`Last-Event-ID` or equivalent); terminal failed/cancelled events; retry-safe turn key; pre-stream `503` vs midstream failure; never partial completed.
- **Automated test:** Restart mid-stream and after commit/before response; verify abandoned runs failed/cancelled, original report preserved, no auto-resend, prior results; duplicate worker turn/expiry; expiry crash; SSE disconnect/reconnect; persisted DB state.

## 12. Stale frontend responses
**Status:** Verified proposal gap; frontend instruction exists but backend lacks versioned writes.
- **Failure scenario:** Older delayed response overwrites newer UI state; two tabs based on stale version overwrite; former owner old page submits mutation; stale item screen reserves delivered item; stale SSE old ownership.
- **Root cause:** Frontend requires ignoring older responses and backend authority; domain has `Case.version`/`FoundItem.version`; API does not expose versions or conditional update contract.
- **Required protection:** Backend authoritative ownership/state checks under lock; expose versions and define conditional writes; reject stale updates stable conflict; frontend tracks request/version ordering; reuse idempotency keys; versioned/ordered SSE; reauth replay.
- **Database-level protection:** Version/`updated_at` maintained; conditional `UPDATE ... WHERE version = expected` or row locks; chat/summary generation versioning; constraints against state regression.
- **API-level protection:** Include version fields; accept expected version/ETag on mutable operations; documented conflict; safe current state in conflict responses; ownership checks every request; versioned SSE.
- **Automated test:** Old owner mutation after transfer rejected; two stale PATCH same version one success/one conflict; stale reservation conflict; frontend ignores out-of-order older GET; replay after auth loss denied; SSE ordering and summary edit CAS.

---

**Final status:** No application files were modified during this review. No runtime defects are asserted as confirmed because no application implementation or test suite exists in this repository. All findings are verified gaps or unresolved decisions in the proposed architecture and API/database documentation.

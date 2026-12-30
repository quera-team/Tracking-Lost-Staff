# Issue #13 — Security and Concurrency Audit

## Scope and implementation decision

**Verified facts**
- Issue #13 is a **review-only security and concurrency audit** and explicitly says **“Do not modify files.”**
- The repository has no application implementation: `backend/` and `frontend/` contain only `AGENTS.md`; there are no models, migrations, services, routes, or tests.
- Architecture documents under `docs/architecture/` remain proposals; Issue #15 is open to consolidate canonical database and API contracts.
- No application files were modified for this task.

**Assumption**
- Findings are assessed against the proposed architecture documents. Because no implementation exists, they are **verified architectural gaps or unresolved risks**, not confirmed runtime bugs.

---

## 1. JWT authentication

- **Failure scenario:** Stolen, expired, or revoked token remains accepted; deactivated user or changed role retains access; refresh token replay; login leaks whether an email exists; weak signing configuration permits token forgery.
- **Root cause:** JWT authentication is required, but token algorithm, claims, expiry, signing-key rotation, refresh rotation/revocation, logout, and exact active-account validation are unresolved.
- **Required protection:** Strict algorithm allowlist; signature/issuer/audience/expiry validation; short-lived access tokens; refresh rotation/revocation; current active-account and role validation; generic login errors; rate limiting; modern password hashing; HTTPS; no secrets or tokens in logs.
- **Database-level protection:** `users.is_active`, `users.role`, `users.password_hash`; if refresh/session persistence is chosen, a durable session/token table or token-version field with hashed identifiers and expiry/revocation timestamps.
- **API-level protection:** Bearer dependency on protected routes; `401` for invalid/expired tokens; generic login failure; refresh rotation/revocation; logout if sessions are persisted; never accept identity or role from request bodies.
- **Automated test:** Expired/tampered/wrong-algorithm/wrong-issuer tokens; inactive user; role change after issuance; refresh replay/revocation; logout; generic login failure; rate-limit behavior; assertion that tokens/secrets never appear in logs/errors.

## 2. Passenger object-level authorization

- **Failure scenario:** Passenger A uses Passenger B’s trip, case, message, event, or stream UUID; passenger creates a case using another passenger’s trip; idempotent replay exposes data after access changes.
- **Root cause:** Ownership policy is documented, but some response schemas/endpoints are undefined, SSE revalidation boundaries are unspecified, and the canonical case–trip passenger composite FK is optional (“if desired”).
- **Required protection:** Every passenger query must include `passenger_id = authenticated_user.id`; never trust client-supplied passenger IDs; return `404` for foreign resources; enforce authorization in the service/query layer; reauthorize idempotency replay; UUIDs are not authorization.
- **Database-level protection:** Composite unique `trips(id, passenger_id)` and composite FK `cases(trip_id, passenger_id) → trips(id, passenger_id)`; ownership indexes; optional RLS as defense in depth.
- **API-level protection:** Explicit ownership checks on trips, cases, messages, events, SSE, and case creation; `404` for inaccessible resources; passenger DTO allowlists; no passenger IDs accepted from bodies.
- **Automated test:** Cross-passenger access to every passenger endpoint/SSE/event returns `404` and no data; foreign trip rejected on case creation; idempotent replay after access loss is denied.

## 3. Agent ownership validation

- **Failure scenario:** Agent A checks ownership, Agent B transfers the case, then A’s message, note, status update, reservation, cancellation, or delivery commits afterward; former owner continues from stale UI; claim on closed/ineligible case; transfer to inactive or non-agent user.
- **Root cause:** Current-assignment checks are required, but not every agent mutation is clearly performed under a case lock/conditional update; `Case.assigned_agent_id` and `CaseAssignment` can diverge; target-agent and same-agent retry behavior are unspecified.
- **Required protection:** Check active role, active account, and current assignment under the same lock/conditional write; atomically release prior assignment, create new assignment, update owner, append event, and store idempotency; validate transfer target; revalidate SSE ownership.
- **Database-level protection:** Partial unique index on `case_assignments(case_id) WHERE released_at IS NULL`; trigger/deferred invariant tying active assignment to `cases.assigned_agent_id`; row locks; append-only events.
- **API-level protection:** Claim compare-and-set returns `409 CASE_ALREADY_CLAIMED` to losers; transfer requires current owner; every agent mutation checks ownership; explicit same-agent/closed-case/target-agent behavior.
- **Automated test:** Concurrent claims produce one winner/no duplicate events; transfer racing with every agent mutation rejects stale owner; former owner loses access immediately; inactive target rejected; concurrent same-key claim replays safely.

## 4. Internal note privacy

- **Failure scenario:** Internal note appears in passenger responses, event payloads, errors/logs, or AI prompts; unauthorized agent or former owner reads notes.
- **Root cause:** Canonical docs require notes to be current-owner-only and excluded from passenger schemas and AI context, but there is no agent read/list endpoint, no explicit field-level serialization allowlist, and alternate docs say any authorized agent may write notes.
- **Required protection:** Separate agent-only DTOs; never serialize ORM models directly; no passenger note endpoint or field; AI context allowlist excluding notes; redact notes from logs/errors; choose and enforce one note policy.
- **Database-level protection:** Dedicated `internal_notes` table; no passenger-facing view; no note text in general event JSON payloads; append-only/no edit-delete unless approved.
- **API-level protection:** Create-note endpoint restricted by policy; define authorized agent read/list endpoint if reviewed; passenger case/message/event/summary schemas omit note fields and content.
- **Automated test:** Passenger responses never contain notes; AI fake captures prompt and asserts notes absent; unauthorized/former agent rejected; event payloads omit note bodies; logs/errors redacted.

## 5. Driver private information

- **Failure scenario:** Passenger or AI sees driver name, mobile, contact, source reference, private marker/clue; logs or errors echo private values.
- **Root cause:** Requirements prohibit passenger/AI exposure, but canonical model has no Driver entity and no agent `DriverReport` response schema; alternate proposals disagree on private fields and storage.
- **Required protection:** Classify each driver-report field as public, support-only, or private; separate passenger/agent DTOs; exclude private fields from AI context; redact logs/errors; if driver identity is stored, define explicit access/retention rules while retaining provenance for authorized support.
- **Database-level protection:** Keep private provenance separate from public projections; access-controlled agent queries/views; no passenger query path to private report fields.
- **API-level protection:** `FoundItemSummary` and passenger case/event schemas exclude private fields; define authorized agent DriverReport DTO; safe conflict/error payloads; AI prompt allowlist.
- **Automated test:** Passenger schema snapshots exclude private fields; AI prompt capture contains only allowed fields; merge retains provenance for agents only; logs/errors do not echo private values.

## 6. AI prompt data isolation

- **Failure scenario:** AI prompt includes internal notes, driver-private data, agent-only events, or another case/passenger’s messages; late AI reply commits after human claim; partial output is stored as completed; provider retention is undefined.
- **Root cause:** Allow-listed context is required in prose, but there is no explicit context-builder contract, field allowlist, canonical AI run/turn entity, cancellation/finalization compare-and-set, or retention policy.
- **Required protection:** Case-scoped context projector accepting only allow-listed fields/sender types; exclude notes, private driver data, agent-only events, and other cases/passengers; AI provider has no persistence or authorization authority; persist run state; cancel live run on human assignment; finalization checks run state and case eligibility; external model calls outside DB transactions; define retention.
- **Database-level protection:** Durable AI run/turn table with case/message links, unique request key, lifecycle state, timestamps/cancellation reason; composite case-scoped message FKs; partial unique live-run index; atomic cancellation transaction.
- **API-level protection:** Internal AI command path; no client-supplied arbitrary context/case IDs; SSE event schema; pre-stream `503` versus terminal `failed`; persist completed message only after successful completion; revalidate ownership on stream.
- **Automated test:** Fake provider captures prompt and asserts no notes/private-driver/other-case data; AI failure preserves original message; claim cancels run and blocks late finalization; timeout/malformed/cancel/SSE disconnect deterministic; tests run offline without credentials.

## 7. Concurrent case assignment

- **Failure scenario:** Two agents both claim the same case and both create assignments; duplicate events; transfer races claim; loser leaves partial event/idempotency; AI completes after claim; old owner mutates after transfer.
- **Root cause:** Compare-and-set and partial unique index intent exist, but full transaction/lock semantics for all competing operations, current-owner consistency, and atomic AI cancellation are not defined.
- **Required protection:** Lock or conditionally update case row; validate case eligibility and actor role/active status; atomically release prior assignment, insert new assignment, update owner, append event, store idempotency result; cancel live AI on assignment; safe idempotent replay.
- **Database-level protection:** Partial unique index `case_assignments(case_id) WHERE released_at IS NULL`; owner/assignment consistency guard; scoped unique idempotency; row locking; append-only events; assignment timestamp/reason checks.
- **API-level protection:** Claim compare-and-set returns `409 CASE_ALREADY_CLAIMED` to losers; transfer requires current owner; claim/transfer require idempotency keys; explicit same-agent/closed-case behavior; ownership rechecked on every mutation.
- **Automated test:** Real PostgreSQL barrier test with many agents: exactly one current owner, one success, no duplicate events; claim versus transfer; transfer versus agent mutations; concurrent same-key claim; assertions on assignment, case, event, and idempotency rows.

## 8. Concurrent reservations

- **Failure scenario:** Two agents reserve one item; delivered/withdrawn item receives active reservation; item status says `RESERVED` without active reservation or vice versa; cancellation/delivery race; retry duplicates; alias item evades uniqueness if merging is used.
- **Root cause:** Partial unique index and row locking are intended, but canonical model lacks concrete triggers/checks for contradictory item state; item status is denormalized; per-case active uniqueness, expiry, and root-alias policy are unresolved.
- **Required protection:** Single transaction locks canonical item root, verifies availability/state, case eligibility, current agent ownership, and recipient; inserts active reservation, updates item state/event/idempotency; cancellation/delivery/expiry use same lock order; delivered/withdrawn items never reservable.
- **Database-level protection:** Partial unique index `reservations(found_item_id) WHERE status='ACTIVE'`; reservation field check constraints; trigger/constraint preventing active reservation for unavailable/delivered/withdrawn item and contradictory status; composite FKs; optional unique active-per-case only if approved.
- **API-level protection:** Current case owner; required idempotency key; stable `409 ITEM_UNAVAILABLE`/conflict; never trust client availability; cancellation requires non-empty reason; explicit expiry/eligibility/recipient rules.
- **Automated test:** Concurrent reservations by different agents/cases yield one active reservation and item `RESERVED`; concurrent same-key requests yield one row/result; direct SQL negative tests for second active, delivered/withdrawn, and contradictory status; cancel versus deliver one terminal outcome; duplicate expiry worker safe; rollback loser leaves no residue.

## 9. Idempotency

- **Failure scenario:** Retried write duplicates message, note, report, item, reservation, cancellation, or delivery; lost response causes duplicate operation; system-actor keys not deduplicated because nullable uniqueness fails; same key/different payload executes incorrectly; former actor replays cached response after losing authorization; crash leaves stuck record.
- **Root cause:** Coverage is inconsistent across endpoints; nullable `actor_user_id` weakens system uniqueness; concurrent in-progress/completion recovery, hash normalization, replay authorization, and entity-key versus ledger authority are undefined; driver-report endpoint self-contradicts on key requirement.
- **Required protection:** One authoritative durable ledger; non-null actor key including system sentinel; actor and operation scope; normalized request hash; atomic business-result persistence; concurrent collision handling; replay reauthorization; defined retention and coverage.
- **Database-level protection:** Unique non-null `(scope, actor_key, operation, key)`; request hash/status/response reference; transactionally written with business change; unique client message key, AI turn key, and delivery linkage; explicit in-progress state if two-phase recovery is chosen.
- **API-level protection:** Required `Idempotency-Key` on all approved retryable writes; same key/same normalized request returns original status/body; same key/different request returns `409 IDEMPOTENCY_KEY_REUSED`; duplicate message returns persisted message; replay only after authorization; documented retention.
- **Automated test:** Same-key replay, different-body conflict, scope isolation; concurrent same-key requests; response-loss after commit; restart retry; replay after ownership/role loss; system actor uniqueness; payload normalization variants; no duplicate delivery confirmation.

## 10. Atomic delivery

- **Failure scenario:** Partial delivery state after failure; lost response causes duplicate confirmation; former owner delivers after transfer; cancellation and delivery both succeed; delivered item reserved again; closed case retains open assignment.
- **Root cause:** Core transaction is described, but canonical steps omit closing the active `CaseAssignment`, unique system confirmation linkage is undefined, and delivery definition/recipient proof remains unresolved.
- **Required protection:** Single transaction locks item/case/reservation in documented order; revalidates current case owner and case = reservation recipient; marks reservation/item delivered; closes/resolves case per approved lifecycle; closes active assignment; appends event; inserts exactly one system confirmation; stores idempotency result; no external call inside transaction.
- **Database-level protection:** Reservation status/field checks; partial unique active reservation; unique delivery record or unique delivery/confirmation command key; composite reservation-case-item FK; consistency triggers for delivered item/reservation/case/assignment; append-only history.
- **API-level protection:** Delivery requires current case owner and idempotency key; returns reservation, item, case, confirmation; stable conflict for invalid terminal state or different command; replay after reauthorization.
- **Automated test:** Injected failure at each write rolls back all; cancel versus deliver yields one legal terminal state; same-key retry/lost response inserts one confirmation; different-key delivered command conflicts; former-owner race rejected; direct DB negative tests; assert all related rows consistent.

## 11. Server restart and recovery

- **Failure scenario:** Crash mid-AI stream leaves partial/pending message or auto-resends; retry after commit/response loss duplicates; multiple workers process same turn/expiry; in-progress idempotency record stuck; SSE reconnect duplicates completion.
- **Root cause:** Testing requires restart/idempotency behavior, but canonical model has no durable AI run/attempt state, startup reconciliation, lease/recovery policy, or explicit SSE resume semantics; alternate proposals define abandoned-run handling.
- **Required protection:** Durable run/message/idempotency state; model I/O outside transactions; unique request/turn keys; startup reconciliation deterministically fails/cancels abandoned work before serving traffic or uses explicit leases; never auto-resend completed/partial output; transactional expiry; SSE reconnect via persisted IDs without duplicate generation.
- **Database-level protection:** Durable idempotency ledger; AI run table with unique request key, message FKs, state, timestamps, lease/owner fields; partial unique live run; message state checks; transactional transitions; optional outbox; atomic expiry selection/update.
- **API-level protection:** SSE reconnect contract (`Last-Event-ID` or equivalent); terminal failed/cancelled events; retry-safe turn key; distinguish pre-stream `503` from midstream failure; never present partial output as completed.
- **Automated test:** Restart mid-stream and after commit/before response; verify abandoned runs failed/cancelled, original report preserved, no auto-resend, retries return prior result; duplicate worker turn/expiry; expiry crash between selection/update; SSE disconnect/reconnect; assert persisted DB state.

## 12. Stale frontend responses

- **Failure scenario:** Older delayed response overwrites newer server state in UI; two tabs submit updates from same stale case version and overwrite each other; former owner’s old page submits mutation; stale item screen reserves delivered item; stale SSE frame shows old ownership.
- **Root cause:** `frontend/AGENTS.md` requires older responses not to overwrite newer state and backend authority, and domain models contain `Case.version`/`FoundItem.version`, but API responses do not expose versions and no conditional-update contract exists.
- **Required protection:** Backend authoritative ownership/state checks under lock; expose resource versions and define conditional writes; reject stale updates with stable conflict; frontend tracks request/version ordering and ignores stale responses; retryable writes reuse idempotency keys; versioned/ordered SSE updates; reauthorize replay.
- **Database-level protection:** Version/`updated_at` maintained on mutations; conditional `UPDATE ... WHERE version = expected` or row locks; chat/summary generation versioning; constraints preventing state regression.
- **API-level protection:** Include version fields in responses; accept expected version/ETag on mutable operations; documented conflict on stale version; safe authoritative current state in conflict responses; ownership checks on every request; versioned SSE events.
- **Automated test:** Old owner mutation after transfer rejected; two stale PATCHes with same version yield one success/one conflict; stale reservation conflicts; frontend ignores out-of-order older GET response; idempotent replay after ownership loss denied; SSE event ordering and summary edit compare-and-set.

---

## Final report

1. **Summary of implementation:** No code implementation performed. Issue #13 requires a read-only security/concurrency analysis and explicitly forbids file modification; the repository has no application implementation.
2. **Changed files:** None for this task.
3. **API changes:** None.
4. **Database changes:** None.
5. **Tests executed and actual results:** No project test suite exists or was run; no test results are claimed.
6. **Known limitations:** Findings are based on unapproved architecture proposals; no runtime behavior could be verified.
7. **Remaining risks:** Security and concurrency guarantees remain unverified until a canonical schema/API is approved and implemented with PostgreSQL integration, concurrency, auth, privacy, failure, and recovery tests.

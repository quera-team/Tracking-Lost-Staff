# Architecture Decisions

**Status:** Proposed decisions for human review. These are architecture proposals, not implementation changes.

## ADR-001: Modular monolith

**Decision:** Keep one FastAPI deployment and one PostgreSQL database, organized by business modules (identity/trips, cases/chat, support, lost-and-found/reservations, AI adapter).  
**Reason:** The six-developer team can work behind stable module interfaces without distributed transactions or early service operations overhead.  
**Alternatives:** Microservices (stronger independent deployment, but adds network and consistency costs); one undifferentiated application package (simpler initially, harder ownership and boundaries).  
**Revisit when:** Independent scaling/deployment or organizational ownership becomes a concrete need.

## ADR-002: PostgreSQL is the invariant authority

**Decision:** Put uniqueness and referential invariants in PostgreSQL and use explicit transactions/row locks for contested commands.  
**Reason:** Application pre-checks alone cannot prevent simultaneous claims/reservations.  
**Alternatives:** Distributed lock (extra failure mode and dependency); serializable isolation for all requests (broader retry cost).  
**Consequence:** Tests must use PostgreSQL for concurrency; migrations own partial indexes and constraints.

## ADR-003: Separate physical item from driver report

**Decision:** Model each found physical object as `FoundItem` and each report/observation as `DriverReport`.  
**Reason:** Several reports can describe the same object, while one object has one reservation state. Provenance is retained.  
**Alternative:** One row per report with duplicated item state, which allows inconsistent reservations and loses canonical identity.

## ADR-004: Explicit case assignment history

**Decision:** Store current owner on Case for efficient authorization and maintain `CaseAssignment` history with a partial unique index allowing one open assignment.  
**Reason:** Supports ownership transfer, auditing, and atomic claim races.  
**Alternative:** Only `assigned_agent_id` on Case (simpler but loses assignment history); derive owner from history (more query complexity).  
**Open point:** Whether supervisors/admins can override assignment is not specified.

## ADR-005: Idempotency is durable and scoped

**Decision:** Use database-backed idempotency records and message client IDs for retryable writes.  
**Reason:** Retries can arrive at another worker or after process restart; in-memory deduplication is insufficient.  
**Alternative:** Client retries without a key (can duplicate operations); cache-only keys (eviction/restart gaps).  
**Open point:** Retention duration and whether every write or only high-risk commands requires a key.

## ADR-006: Delivery is a single database transaction

**Decision:** Make reservation, found item, case, event, confirmation message, and idempotency result commit together. Emit external updates after commit; add transactional outbox if delivery guarantees require it.  
**Reason:** Avoid partially delivered items and duplicate confirmations.  
**Alternatives:** Saga (unnecessary for DB-only writes); independent commits (violates atomicity).  
**Open point:** Meaning of “delivered” (physical handoff vs confirmed by passenger) and whether proof/recipient signature is required.

## ADR-007: REST for commands/queries, SSE for AI streaming

**Decision:** Use REST for standard API operations and SSE for streamed AI output, with terminal event types and persisted message IDs.  
**Reason:** Matches the stated stack/workflow and handles one-way token streaming simply.  
**Alternatives:** WebSocket (bidirectional control, more lifecycle complexity); polling (less responsive).  
**Open point:** Whether non-AI case updates also require real-time push; SSE reconnect and multi-tab semantics need definition.

## ADR-008: Provider-independent AI boundary

**Decision:** Isolate OpenAI/HTTPX behind an injected provider protocol; tests use a deterministic fake and block outbound calls.  
**Reason:** Offline/keyless tests and independent failure handling. Passenger message persistence precedes external generation.  
**Alternatives:** Direct SDK calls in routes/services (harder to test and swap); mandatory live provider tests (flaky and credential-dependent).  
**Open point:** Model, retention, prompt policy, and whether summaries are generated synchronously or by a worker.

## ADR-009: Opaque IDs and object-level authorization

**Decision:** Use UUIDs as public identifiers and enforce passenger ownership/current agent assignment at every service boundary. Return 404 for unauthorized passenger-owned resources.  
**Reason:** IDs do not grant access; explicit scope checks prevent IDOR and reduce existence leaks.  
**Alternative:** Role-only route checks (insufficient for per-object privacy).

## ADR-010: Proposed module ownership and integration

**Decision:** Split the six developers into three two-person feature groups, aligned with the existing scenario document, and appoint the PM to own acceptance criteria and open product questions.  
**Reason:** Each group has a vertical slice while cross-module contracts are explicit.  
**Alternatives:** Layer-based ownership (creates handoffs); one person per feature (too many integration edges).

| Team | Module boundary | Owns | Consumes/shared interfaces |
|---|---|---|---|
| A (2 developers) | Identity, auth, trips, passenger shell/workflow | User/trip APIs, token identity, passenger trip selection | Shared User/Trip IDs, auth dependencies, `Case` public schemas |
| B (2 developers) | Cases, messages, support queue/assignment, AI orchestration | Case lifecycle, conversation API, assignment, SSE adapter | Auth context, item/reservation command interface, AI provider protocol |
| C (2 developers) | Driver reports, found items, matching workflow, reservations/delivery | Inventory model/API, merge, reservation/delivery transaction | Case ownership authorization interface, event/idempotency contracts |
| Project manager | Product acceptance, prioritization, unresolved policy decisions | Definition of done and review coordination | Approves semantics for lifecycle, privacy, cancellation, delivery |

Shared interfaces to freeze before parallel implementation: UUID and enum conventions; Pydantic schemas/error envelope; `CurrentUser` auth context; async session/transaction ownership; idempotency contract; case ownership policy; event taxonomy; pagination; clock/timezone; AI provider protocol. Modules expose service-level commands/queries and schemas; avoid importing another module's repositories or writing its tables except through documented transaction services. Cross-module commands should accept IDs and an authenticated actor context.

Dependency order: Identity/auth and shared primitives unblock all modules. Case schema/lifecycle and ownership policy unblock support and reservation workflows. Inventory schema and active-reservation constraint unblock reservation API. AI adapter depends on message contract but should not block basic case creation. Delivery integration depends on all case, inventory, message, and idempotency contracts. Integrate vertical slices early against PostgreSQL migrations.

## Unresolved questions for review

1. What are the exact complete requirements in the supplied PDF, and which take precedence if they differ from `senario.md`?
2. Can one passenger have multiple active cases for the same trip/item, and can cases be reopened?
3. What exact case statuses and legal transitions are required? Does `OPEN` mean waiting for an agent?
4. Can an agent own multiple cases concurrently? Are supervisors/admins in scope?
5. Does reservation expire? What is TTL, and can a passenger cancel or only an agent?
6. Does cancellation automatically return item to inventory, and can the same case reserve a different item?
7. What is the driver report source/authentication and what is the deduplication identity beyond tracking code?
8. What constitutes a confirmed delivery, who can perform it, and is proof/signature needed?
9. Are trips imported from an external source or entered by passengers? What fields and retention apply?
10. Which authentication/refresh mechanism, account recovery, and rate limits are required?
11. Which fields may be sent to AI, how long are prompts/responses retained, and may passenger request deletion?
12. Are passenger/agent updates required in real time beyond AI SSE? What latency/availability targets apply?
13. What pagination/filter/reporting volume, data retention, audit immutability, backup, and deployment targets are required?
14. Should event notifications use an outbox from day one, or is best-effort post-commit SSE sufficient?

## Review status

This proposal is ready for product and engineering review. Finalize the unresolved domain policies and reconcile this proposal with the complete supplied PDF before implementation begins.

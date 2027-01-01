# Architecture Decisions

**Status:** Canonical architecture decision record; decisions are governed by their status and approval evidence in [decision-register.md](decision-register.md) (§ Approval log)
**Authority:** This document records architecture decisions and their rationale. Unresolved product and architecture choices are tracked only in the decision register.

## ADR-001: Modular monolith

**Decision:** Keep one FastAPI deployment and one PostgreSQL database, organized by business modules: identity/trips, cases/chat, support, lost-and-found/reservations, and AI adapter.
**Reason:** The team can work behind stable module interfaces without distributed transactions or early service operations overhead.
**Alternatives:** Microservices (stronger independent deployment, but adds network and consistency costs); one undifferentiated application package (simpler initially, harder ownership and boundaries).
**Revisit when:** Independent scaling, deployment, or organizational ownership becomes a concrete need.

## ADR-002: PostgreSQL is the invariant authority

**Decision:** Put uniqueness and referential invariants in PostgreSQL and use explicit transactions and row locks for contested commands.
**Reason:** Application pre-checks alone cannot prevent simultaneous claims or reservations.
**Alternatives:** Distributed lock (extra failure mode and dependency); serializable isolation for all requests (broader retry cost).
**Consequence:** Tests must use PostgreSQL for concurrency; migrations own partial indexes and constraints.

## ADR-003: Separate physical item from driver report

**Decision:** Model each found physical object as `FoundItem` and each report or observation as `DriverReport`.
**Reason:** Several reports can describe the same object while one object has one reservation state. Provenance is retained.
**Alternative:** One row per report with duplicated item state, which allows inconsistent reservations and loses canonical identity.

## ADR-004: Explicit case assignment history

**Decision:** Store the current owner on `Case` as `assigned_agent_id` and maintain `CaseAssignment` history with a partial unique index allowing one open assignment.
**Reason:** Supports ownership transfer, auditing, and atomic claim races.
**Alternative:** Only `assigned_agent_id` on `Case` (simpler but loses assignment history); derive owner from history (more query complexity).
**Approved decision link:** D-019 approves keeping only `PASSENGER` and `SUPPORT_AGENT` in v1 with no supervisor or administrator override.

## ADR-005: Idempotency is durable and scoped

**Decision:** Use database-backed `idempotency_records` and message client IDs for retryable writes.
**Reason:** Retries can arrive at another worker or after process restart; in-memory deduplication is insufficient.
**Alternative:** Client retries without a key (can duplicate operations); cache-only keys (eviction or restart gaps).
**Open point:** Retention duration and replay authorization are D-008 and D-016.

## ADR-006: Delivery is a single database transaction

**Decision:** Make reservation, found item, case, assignment, event, confirmation message, and idempotency result commit together. Emit external updates after commit; add a transactional outbox if delivery guarantees require it.
**Reason:** Avoid partially delivered items and duplicate confirmations.
**Alternatives:** Saga (unnecessary for database-only writes); independent commits (violates atomicity).
**Approved decision links:** D-007 defines delivery as a recorded physical handoff confirmed by the authorized agent with no signature or proof in v1; D-015 adds no outbox in the first implementation slice unless durable notification delivery is required. **Open point:** Receipt replay after ownership changes is D-008 (PROPOSED).

## ADR-007: REST for commands/queries, SSE for AI streaming

**Decision:** Use REST for standard API operations and SSE for streamed AI output, with terminal event types and persisted message IDs.
**Reason:** Matches the stated stack and workflow and handles one-way token streaming simply.
**Alternatives:** WebSocket (bidirectional control, more lifecycle complexity); polling (less responsive).
**Approved decision link:** D-014 scopes v1 SSE to AI turns with persisted event or message IDs; durable delivery of all case updates and reconnect/replay semantics are not promised until cursor retention and replay are specified.

## ADR-008: Provider-independent AI boundary

**Decision:** Isolate OpenAI/HTTPX behind an injected provider protocol; tests use a deterministic fake and block outbound calls.
**Reason:** Offline and keyless tests, independent failure handling, and passenger message persistence before external generation.
**Alternatives:** Direct SDK calls in routes or services (harder to test and swap); mandatory live provider tests (flaky and credential-dependent).
**Open point:** Model, prompt retention, and summary execution policy are D-013.

## ADR-009: Opaque IDs and object-level authorization

**Decision:** Use UUIDs as public identifiers and enforce passenger ownership and current agent assignment at every service boundary. Return `404` for unauthorized passenger-owned resources.
**Reason:** IDs do not grant access; explicit scope checks prevent IDOR and reduce existence leaks.
**Alternative:** Role-only route checks (insufficient for per-object privacy).

## ADR-010: Team model and module ownership

**Decision:** Use five developers and one Project Manager. The Project Manager prioritizes work, approves requirements and acceptance criteria, coordinates shared architecture and API/database contracts, resolves cross-module conflicts, and coordinates integration and release readiness. Each issue has one accountable developer who works in an isolated branch/worktree and submits a PR for human review.
**Reason:** A small developer group with explicit module boundaries keeps cross-module contracts explicit while the Project Manager retains acceptance and integration authority.
**Alternatives:** Layer-based ownership (creates handoffs); one person per feature (too many integration edges).

| Module boundary | Owns | Consumes or shares |
|---|---|---|
| Identity, auth, trips, passenger shell and workflow | User and trip APIs, token identity, passenger trip selection | Shared user/trip IDs, auth dependencies, public case schemas |
| Cases, messages, support queue and assignment, AI orchestration | Case lifecycle, conversation API, assignment, SSE adapter | Auth context, item/reservation command interface, AI provider protocol |
| Driver reports, found items, matching workflow, reservations and delivery | Inventory model and API, merge, reservation and delivery transaction | Case ownership authorization interface, event and idempotency contracts |

Developers are assigned to issues by the Project Manager and may work across module boundaries. Shared architecture and API/database contracts are coordinated by the Project Manager before implementation.

Shared interfaces to freeze before parallel implementation: UUID and enum conventions; Pydantic schemas and error envelope; authenticated user context; async session and transaction ownership; idempotency contract; case ownership policy; event taxonomy; pagination; clock and timezone; AI provider protocol. Modules expose service-level commands and queries and schemas. Avoid importing another module's repositories or writing its tables except through documented transaction services.

Dependency order: identity/auth and shared primitives unblock all modules. Case schema, lifecycle, and ownership policy unblock support and reservation workflows. Inventory schema and active-reservation constraint unblock reservation API. AI adapter depends on the message contract but should not block basic case creation. Delivery integration depends on case, inventory, message, and idempotency contracts. Integrate vertical slices early against PostgreSQL migrations.

## Decision governance

All choices, approved and unresolved, are recorded in [decision-register.md](decision-register.md), with approval evidence and dates in § Approval log. A recommendation in the register is not approved until its status is `APPROVED` with recorded evidence and date. Do not create a second unresolved-questions list in this document.

The Project Manager currently also serves as Project Owner; the two roles are held by the same person. The Project Owner has final authority to approve or reject architecture decisions, while the Project Manager coordinates decisions and maintains the decision register. Delegation of final decision authority is valid only when dated, scoped, and recorded in [decision-register.md](decision-register.md#decision-authority-and-governance). The canonical governance role definitions, decision-entry fields, status definitions, and approval workflow are in [decision-register.md](decision-register.md#decision-authority-and-governance). Technical Authority, Security Reviewer, Domain Owners, and the decision-level Independent Reviewer remain `UNKNOWN` until explicitly assigned.

### Review separation

- **Architecture decision review:** examines proposal completeness, alternatives and trade-offs, dependencies, impacted canonical documents, acceptance criteria, and consistency with the ADRs.
- **Technical and security review:** Technical Authority and Domain Owners review technical architecture, API, database, concurrency, persistence, migration, and integration impacts; Security Reviewer reviews authentication, authorization, privacy, personal data, AI boundaries, retention, replay, delivery access, and security-sensitive operations. Project Owner risk acceptance applies only to residual project and business risks and cannot waive mandatory security or privacy requirements or override legal or regulatory obligations.
- **Independent human Pull Request review:** required for repository changes by `.github/GITFLOW.md` §4 and §8. It is separate from architecture decision review and decision approval; an approving decision or PR review does not substitute for the other. The reviewer must be an independent human other than the PR author, and authors cannot approve or merge their own PRs.
- **AI review:** advisory only and cannot replace architecture decision review, technical or security review, independent human Pull Request review, or final Project Owner approval.

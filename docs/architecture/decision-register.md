# Architecture Decision Register

**Project:** Tracking Lost Staff
**Baseline branch:** `develop`
**Parent work item:** GitHub Issue #15
**Inputs:** Issues #11 and #14; Backend Security Review dated 2026-12-30; documentation consolidation audit
**Owner:** Project Manager
**Status:** Active decision register; a recommendation is not an approved decision

This register records the current proposal, the recommended direction, and unresolved product choices. A recommendation is not an approved decision.

## Status definitions

- `OPEN`: no decision has been made.
- `PROPOSED`: a recommended option is recorded but not approved.
- `APPROVED`: the project owner explicitly approved the decision.
- `BLOCKED`: cannot be decided until a dependency is resolved.
- `REJECTED`: the proposed option was rejected.

## Decisions

### D-001 — Trip association on case creation

- **Priority:** P0
- **Status:** OPEN
- **Finding:** The consolidated product workflow describes trip selection, while the canonical API and domain baseline keep `trip_id` optional pending this decision.
- **Question:** Must every case be associated with a trip?
- **Recommendation:** Require a trip for the initial passenger workflow, unless the product explicitly supports reports without a known trip.
- **Alternatives:** (A) mandatory trip; (B) optional trip.
- **Impacted documents:** `api-contracts.md`, `domain-model.md`, `database-design.md`, `business-rules.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-002 — Case-to-lost-item cardinality

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** A case stores one set of lost-item attributes and a reservation refers to one case and one found item. The intended cardinality is not stated as an explicit invariant.
- **Question:** Can one case describe multiple distinct lost physical items?
- **Recommendation:** One case represents one lost physical item. A passenger reporting multiple items creates separate cases.
- **Alternatives:** (A) one item per case; (B) multiple items per case.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`.
- **Approval:** Pending PM decision.

### D-003 — Multiple cases may refer to one found item

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** The item is the canonical physical object and reservation uniqueness is item-scoped. The model permits reservation history for an item.
- **Question:** May multiple cases be matched to the same physical item?
- **Recommendation:** Yes, multiple cases may be linked as candidate or confirmed matches, but only one active reservation may exist for the physical item at a time. Define what happens to other matched cases after reservation and delivery.
- **Alternatives:** (A) multiple cases may match one item; (B) one case per item.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`.
- **Approval:** Pending PM decision.

### D-004 — Canonical physical-item identity and duplicate items

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** Linking multiple `DriverReport` rows to one `FoundItem` does not prevent duplicate `FoundItem` rows from representing the same real-world object.
- **Question:** How are duplicate canonical item records reconciled?
- **Recommendation:** Keep report linking separate from item identity reconciliation. Require an authorized human confirmation before treating two item records as the same object. Do not merge or reconcile records while doing so would invalidate an active reservation or delivery history. Unresolved identity must not be reservable.
- **Alternatives:** (A) manual confirmation; (B) automated candidate detection plus manual confirmation; (C) automatic merge.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `business-rules.md`, `api-contracts.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-005 — Reservation expiration

- **Priority:** P0
- **Status:** OPEN
- **Finding:** Historical proposals used an expiry state, but the canonical consolidation baseline omits automatic expiry and `expires_at` until a TTL, worker, retry policy, and race behavior are approved.
- **Question:** Do reservations expire automatically in v1?
- **Recommendation:** No automatic expiry in v1. Keep the reservation status set to `ACTIVE`, `CANCELLED`, and `DELIVERED` unless a TTL and worker policy are approved.
- **Alternatives:** (A) no automatic expiry in v1; (B) fixed TTL; (C) agent-selected expiry.
- **Impacted documents:** `database-design.md`, `domain-model.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-006 — Reservation cancellation authority

- **Priority:** P1
- **Status:** PROPOSED
- **Finding:** Current business rules require a non-empty reason and current case ownership.
- **Recommendation:** Keep cancellation restricted to the current case owner. Cancellation must target a specific `reservation_id`; an old cancellation must never alter a newer reservation.
- **Alternatives:** Current owner only; supervisor override only if a supervisor role is introduced.
- **Impacted documents:** `api-contracts.md`, `business-rules.md`, `database-design.md`, `product-requirements.md`.
- **Approval:** Pending PM confirmation.

### D-007 — Meaning of delivery

- **Priority:** P0
- **Status:** OPEN
- **Finding:** Atomic delivery is specified, but the business meaning of “delivered” and proof requirements remain open.
- **Question:** Does delivery mean the agent physically hands the item to the passenger, or does the passenger also need to confirm receipt? Is proof or signature required?
- **Recommendation:** For v1, define delivery as a recorded physical handoff confirmed by the authorized agent; do not collect signature or proof unless the product requires it.
- **Alternatives:** (A) agent records handoff; (B) passenger confirms receipt; (C) both parties confirm with optional proof.
- **Impacted documents:** `business-rules.md`, `api-contracts.md`, `domain-model.md`, `database-design.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-008 — Delivery receipt replay after access changes

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** A committed delivery may succeed while the HTTP response is lost. The original actor may no longer be the current case owner when retrying.
- **Recommendation:** Permit the original authenticated actor to retrieve only the minimal result or receipt of their original idempotent delivery command. Do not grant full case or message access.
- **Alternatives:** (A) minimal original-actor receipt; (B) current owner only; (C) supervisor-only.
- **Impacted documents:** `api-contracts.md`, `business-rules.md`, `security-requirements.md`, `product-requirements.md`.
- **Approval:** Pending PM decision.

### D-009 — Current owner representation

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** The domain model stores `Case.assigned_agent_id` and also stores assignment history.
- **Recommendation:** Keep both for efficient authorization and audit history, but enforce that the current-owner pointer equals the one open assignment. It must be null when the case is not in `IN_PROGRESS`. Use a database-enforced consistency mechanism.
- **Alternatives:** (A) pointer plus history with enforced consistency; (B) derive owner from assignment history only.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `business-rules.md`, `testing-strategy.md`.
- **Approval:** Pending technical decision.

### D-010 — Authentication and refresh-token scheme

- **Priority:** P0
- **Status:** OPEN
- **Finding:** JWT access tokens are required, but the refresh mechanism remains unresolved.
- **Recommendation:** Short-lived signed access JWT plus opaque, random refresh token stored hashed server-side, rotated on use, with reuse detection and revocation. Deliver the refresh token in a Secure, HttpOnly, SameSite cookie if the deployment and browser model support it.
- **Alternatives:** Rotating opaque refresh token; JWT refresh token with server-side revocation; server-side session.
- **Impacted documents:** `api-contracts.md`, `domain-model.md`, `database-design.md`, `architecture-decisions.md`, `security-requirements.md`, `product-requirements.md`.
- **Approval:** Pending technical and product decision.

### D-011 — Authentication identifier

- **Priority:** P1
- **Status:** PROPOSED
- **Finding:** The canonical API and domain baseline use normalized email. Historical database proposals used a different login identifier and are archived.
- **Recommendation:** Use normalized unique email consistently.
- **Alternatives:** Email; username; both.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `product-requirements.md`.
- **Approval:** Pending PM confirmation.

### D-012 — Former-agent read access

- **Priority:** P1
- **Status:** PROPOSED
- **Finding:** Current business rules revoke former-owner access, while the security review asks that read and write permissions be explicitly distinguished.
- **Recommendation:** Former agents lose case, message, note, and reservation access after transfer. They retain only their own assignment or audit record where required. Add supervisor access only through a separately specified role and policy.
- **Alternatives:** No case access after transfer; read-only historical case access; supervisor-mediated access.
- **Impacted documents:** `business-rules.md`, `api-contracts.md`, `security-requirements.md`, `product-requirements.md`.
- **Approval:** Pending PM confirmation.

### D-013 — AI context and prompt retention

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** AI context must exclude internal notes, private driver data, other passengers' data, secrets, and non-public events. Retention policy is unresolved.
- **Recommendation:** Build context server-side from an explicit allow-list for one authorized case. Do not persist raw prompts by default; persist minimal model-run metadata. Never send internal notes or driver-private data to the provider.
- **Alternatives:** Minimal metadata only; encrypted prompt retention with a defined purpose and retention period.
- **Impacted documents:** `business-rules.md`, `domain-model.md`, `api-contracts.md`, `security-requirements.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM and security decision.

### D-014 — SSE scope and reconnect semantics

- **Priority:** P1
- **Status:** OPEN
- **Finding:** The API contract defines AI streaming; architecture documents do not fully define whether case or assignment updates also require real-time delivery or how reconnect cursors work.
- **Recommendation:** V1 SSE supports AI turns and persisted event or message IDs. Do not promise durable delivery of all case updates until cursor retention and replay semantics are specified.
- **Alternatives:** AI-only SSE; AI plus case events; separate event stream for all case updates.
- **Impacted documents:** `api-contracts.md`, `architecture-decisions.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-015 — Transactional outbox

- **Priority:** P1
- **Status:** OPEN
- **Finding:** Existing documents allow post-commit best-effort notifications or an outbox if guaranteed delivery is required.
- **Recommendation:** Do not add an outbox in the first implementation slice unless product requirements demand durable notification delivery. Database state remains authoritative; notifications are emitted after commit.
- **Alternatives:** (A) best-effort post-commit events; (B) transactional outbox with retry and idempotent consumers.
- **Impacted documents:** `database-design.md`, `business-rules.md`, `architecture-decisions.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

### D-016 — Idempotency retention and replay

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** The API proposal suggests at least 24 hours, but retention is not finalized. `api-contracts.md` §4 leaves retention duration open in D-016, while `idempotency_records.expires_at` is a provisional column whose population and cleanup depend on this decision. Delivery needs durable duplicate protection beyond short-lived cache retention.
- **Question:** What retention window and replay policy apply to idempotency records?
- **Recommendation:** Define a general retention window as a proposal (initial proposal: at least 24 hours; the API contract does not currently specify a retention period) and a durable unique delivery command or receipt reference. Reauthorize access before replaying stored responses; never replay sensitive full resources solely because a key matches.
- **Alternatives:** Fixed TTL for all commands; operation-specific TTL; permanent business-level uniqueness for terminal actions.
- **Impacted documents:** `api-contracts.md`, `database-design.md`, `business-rules.md`, `security-requirements.md`, `product-requirements.md`.
- **Approval:** Pending PM decision.

### D-017 — Optimistic concurrency and stale clients

- **Priority:** P1
- **Status:** PROPOSED
- **Finding:** `Case` and `FoundItem` have version fields, but the API does not specify expected-version or ETag behavior.
- **Recommendation:** Use monotonic resource versions for contested mutations. Require expected version or `If-Match` for operations where stale state can cause incorrect ownership, reservation, cancellation, or delivery behavior. Return a safe conflict or precondition response.
- **Alternatives:** Explicit `expected_version`; HTTP ETag and `If-Match`.
- **Impacted documents:** `api-contracts.md`, `domain-model.md`, `database-design.md`, `business-rules.md`, `security-requirements.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending technical decision.

### D-018 — Case lifecycle, duplicate cases, and reopening

- **Priority:** P0
- **Status:** OPEN
- **Finding:** The canonical baseline uses `AI_ACTIVE`, `WAITING_FOR_AGENT`, `IN_PROGRESS`, and `CLOSED`, but reopening and duplicate-case policy remain unresolved.
- **Recommendation:** Define an explicit transition table before implementation. For v1, prefer terminal `CLOSED` with no reopen; a new report creates a new case. Do not add a uniqueness constraint on passenger, trip, or item until duplicate-report policy is decided.
- **Alternatives:** Reopen existing case; create new case; allow both with explicit duplicate detection.
- **Impacted documents:** `business-rules.md`, `domain-model.md`, `database-design.md`, `api-contracts.md`, `product-requirements.md`.
- **Approval:** Pending PM decision.

### D-019 — Support-agent workload and supervisor role

- **Priority:** P1
- **Status:** OPEN
- **Finding:** The role model currently includes only `PASSENGER` and `SUPPORT_AGENT`; agent case-count limits and supervisor override are unspecified.
- **Recommendation:** Keep only the two current roles in v1. Do not add a supervisor or administrator role or case workload limit without a concrete requirement.
- **Alternatives:** Add supervisor; add configurable workload limits.
- **Impacted documents:** `domain-model.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`.
- **Approval:** Pending PM confirmation.

### D-020 — Documentation authority and legacy artifact disposition

- **Priority:** P0
- **Status:** APPROVED
- **Finding:** Architecture, review, legacy, and competing proposal documents were mixed in `docs/architecture/` without an authority marker.
- **Recommendation:** Establish the authority map in `documentation-audit-report.md`; keep one canonical document per subject; move review evidence to `docs/reviews/`; archive legacy schemas and competing proposals under `docs/archive/`; delete only generated artifacts whose content is reproducible or already preserved.
- **Alternatives:** Keep all documents active with status banners; delete historical proposals immediately; create a separate documentation portal.
- **Impacted documents:** `README.md`, `AGENTS.md`, all `docs/architecture/` documents, `docs/reviews/`, `docs/development/`.
- **Approval:** Approved by the repository user's explicit documentation consolidation request on 2026-12-30.
- **Amendment (2026-12-31):** The Project Manager approved moving the single authoritative documentation authority map to `README.md` §10. `documentation-audit-report.md` and the other 2026-12-30 consolidation records were moved to `docs/archive/consolidation-2026-12-30/` as historical evidence; the audit report now links to `README.md` §10 instead of maintaining a competing authority map, and the AI-agent policy directs agents to `README.md` §10. The original 2026-12-30 decision and approval above are preserved unchanged; this amendment changes only the authority-map location and the placement of the consolidation meta-records.

### D-021 — Canonical database schema baseline

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** `database-design.md`, the archived legacy schema, Phase 08, and V3 defined incompatible schemas, identifiers, statuses, and transaction models.
- **Recommendation:** Use `database-design.md` as the single canonical database design and adopt the Issue #11 recommended 17-table model: UUID identifiers, `case_assignments`, `case_item_matches`, `item_events`, `internal_notes`, `model_runs`, `chat_summaries`, `reservations`, and `idempotency_records`. Archive the competing schemas and legacy ERD after preserving useful constraints.
- **Alternatives:** Adopt Phase 08; adopt V3; retain multiple schema proposals.
- **Impacted documents:** `database-design.md`, `domain-model.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`, `testing-strategy.md`, `security-requirements.md`.
- **Approval:** Pending PM and technical review.

### D-022 — Canonical role, status, and field vocabulary

- **Priority:** P0
- **Status:** PROPOSED
- **Finding:** Documents used competing role names, authentication identifiers, item references, owner pointers, and status sets.
- **Recommendation:** Use `PASSENGER` and `SUPPORT_AGENT` for user roles; `AGENT` for message sender type; normalized unique `email` for authentication; `found_item_id` for reservation references; `assigned_agent_id` for the current-owner pointer; `CaseAssignment` for history; and the status sets defined in `database-design.md`. Treat archived proposal names as historical aliases only.
- **Alternatives:** Use `OPERATOR` and `username`; support both names; defer vocabulary until implementation.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`, `testing-strategy.md`, `security-requirements.md`.
- **Approval:** Pending PM and technical review.

### D-023 — Product requirements authority

- **Priority:** P1
- **Status:** APPROVED
- **Finding:** Product behavior was spread across `README.md`, the archived scenario file, business rules, and the API contract; no single product-requirements document existed.
- **Recommendation:** Create `product-requirements.md` by consolidating only requirements already present in the repository. Mark unresolved product choices as links to this register rather than inventing behavior.
- **Alternatives:** Keep the scenario file as the only product document; treat README as product requirements; defer product documentation.
- **Impacted documents:** `README.md`, `product-requirements.md`, `business-rules.md`, `api-contracts.md`.
- **Approval:** Approved by the repository user's explicit documentation consolidation request on 2026-12-30.

### D-024 — Documentation ownership and maintenance

- **Priority:** P1
- **Status:** PROPOSED
- **Finding:** `.github/CODEOWNERS` contains only commented examples; no document ownership or review cadence is active.
- **Question:** How are documentation ownership and maintenance assigned?
- **Recommendation:** Assign real GitHub owners for `docs/architecture/`, `docs/development/`, `docs/reviews/`, `.github/`, backend, and frontend; require canonical-document updates when a shared contract changes; use Git history, PR records, and the decision register for change traceability rather than maintaining a separate per-file change log.
- **Alternatives:** Keep ownership informal; assign a single documentation owner; defer until team usernames are available.
- **Impacted documents:** `.github/CODEOWNERS`, `AGENTS.md`, `docs/development/ai-agent-policy.md`, `docs/development/multi-agent-workflow.md`.
- **Approval:** Pending PM and repository-admin confirmation.

### D-025 — Deployment and operations documentation

- **Priority:** P2
- **Status:** OPEN
- **Finding:** The repository has a physical-view deployment description but no deployment, environment, backup, retention, or operational runbook.
- **Recommendation:** Create `docs/development/deployment.md` only after deployment target, environment ownership, backup and retention, and operational requirements are approved.
- **Alternatives:** Document deployment in README; defer until implementation; use an external operations runbook.
- **Impacted documents:** `README.md`, `docs/development/`, `architecture-decisions.md`.
- **Approval:** Pending PM and operations decision.

### D-026 — Match requirement for reservation

- **Priority:** P1
- **Status:** OPEN
- **Finding:** The canonical baseline models `CaseItemMatch` and accepts an optional `match_id` on a reservation. The repository does not state whether a confirmed match is mandatory before reservation.
- **Question:** Must every reservation reference a confirmed `CaseItemMatch`?
- **Recommendation:** Require a confirmed match when the matching workflow is active; allow an explicit product exception only if the PM approves reservation without a match.
- **Alternatives:** (A) confirmed match mandatory; (B) optional match; (C) match optional for some item categories.
- **Impacted documents:** `business-rules.md`, `api-contracts.md`, `domain-model.md`, `database-design.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Pending PM decision.

## Mandatory security invariants

These are requirements, not optional product preferences:

1. Passenger object access is scoped to the authenticated passenger; inaccessible passenger resources return `404`.
2. A support role alone does not grant case access; restricted operations require current ownership.
3. Ownership is rechecked under the relevant transaction or lock before contested writes.
4. Internal notes are never returned to passengers or sent to the AI provider.
5. Driver-private data is never returned to passengers or sent to the AI provider.
6. AI context is server-built, allow-listed, and scoped to one authorized case.
7. Passwords are stored only as strong password hashes; credentials and tokens are not logged.
8. Critical operations use durable idempotency and database constraints.
9. Delivery is all-or-nothing.
10. PostgreSQL integration tests prove concurrency and integrity guarantees.

## Approval log

| Decision | Status | Approved by | Date | Notes |
|---|---|---|---|---|
| D-020 | APPROVED | Repository user | 2026-12-30 | Explicit request to remove redundant documentation and establish canonical authority. |
| D-020 amendment | APPROVED | Project Manager | 2026-12-31 | Single authority map moved to `README.md` §10; 2026-12-30 consolidation records archived as historical evidence. Original D-020 approval preserved. |
| D-023 | APPROVED | Repository user | 2026-12-30 | Explicit request to consolidate canonical documentation. |
| D-001 to D-019, D-021, D-022, D-024, D-025 | Pending or open | — | — | Draft register created from repository proposals and completed reviews. |
| D-026 | OPEN | — | — | Added during consolidation to record the match requirement gap. |

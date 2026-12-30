# Architecture Decision Register

**Project:** Tracking Lost Staff  
**Status:** In progress  
**Source reviews:** Issues #11 and #14  
**Owner:** Project Manager

## 1. Decision Status Definitions

| Status | Meaning |
|---|---|
| OPEN | No recommendation or decision has been established. |
| PROPOSED | A recommendation exists but requires stakeholder approval. |
| APPROVED | Responsible stakeholders explicitly approved the decision. |
| REJECTED | The proposed option was rejected. |
| BLOCKED | Cannot be decided until another dependency is resolved. |

A decision must not be marked `APPROVED` solely because Codex or a developer recommends it.

## 2. Critical Decisions

### D-001 — Trip Association

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** PM, Team A, Team B

**Question:** Must every case belong to a trip?

**Finding:** Existing API contracts allow an optional trip, while the proposed database schema requires one.

**Proposed option:** Every case must reference exactly one trip belonging to the passenger.

**Alternatives:**
- A. Require a trip for every case.
- B. Allow cases without a trip.

**Impact:** Case creation API, database constraints, passenger workflows.

**Final decision:** Pending.

---

### D-002 — Case and Physical Item Cardinality

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** PM, Team B, Team C

**Question:** Can one case represent multiple physical items?

**Finding:** The proposed database model assumes one physical item per case, but the business workflow needs explicit confirmation.

**Proposed option:** One case represents one physical item.

**Alternatives:**
- A. One case represents one physical item.
- B. One case can represent multiple physical items.

**Impact:** Database relationships, matching, reservation, delivery, API contracts.

**Final decision:** Pending.

---

### D-003 — Multiple Cases for One Physical Item

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** PM, Team B, Team C

**Question:** Can multiple passenger cases refer to the same physical item?

**Proposed option:** Allow multiple cases to reference the same physical item, but enforce reservation and delivery rules at the physical-item level.

**Alternatives:**
- A. Multiple cases may reference one item.
- B. One item can belong to only one case.

**Impact:** Matching, reservations, item ownership, database constraints.

**Final decision:** Pending.

---

### D-004 — Physical Item Identity and Duplicate Reports

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** Team C, PM

**Question:** How do we determine whether multiple driver reports describe the same physical object?

**Finding:** A unique reservation constraint on `found_item_id` does not prevent duplicate physical objects from being represented by different IDs.

**Proposed option:**
- Keep driver reports separate from physical-item identity.
- Require explicit confirmation before merging physical-item records.
- Prevent merging when it would violate active reservation or delivery invariants.
- Reconcile identity before allowing reservation.

**Alternatives:**
- A. Manual confirmation by an authorized agent.
- B. Automatic matching with manual confirmation for ambiguous results.
- C. Automatic merging based on matching confidence.

**Impact:** Database design, matching algorithm, reservation concurrency.

**Final decision:** Pending.

---

### D-005 — Reservation Uniqueness

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** Team A, Team C

**Question:** What exactly prevents multiple reservations for the same physical item?

**Proposed option:**
- Enforce item-level uniqueness in PostgreSQL.
- Define which reservation states prevent another reservation.
- Use transactions and row-level locking.
- Check physical-item identity before creating a reservation.

**Alternatives:**
- A. Item-level uniqueness only.
- B. Item-level and case-level uniqueness.
- C. Different reservation scopes depending on business workflow.

**Impact:** Database indexes, reservation API, concurrency tests.

**Final decision:** Pending.

---

### D-006 — Reservation Lifecycle and Permissions

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** PM, Team C

**Question:** Who can create, cancel, and expire reservations?

**Proposed option:**
- Current case owner can cancel a reservation.
- Reservation expiration must be explicitly defined.
- Cancellation must target a specific `reservation_id`.
- Cancellation of an old reservation must not affect a newer reservation.

**Alternatives:**
- A. Current case owner only.
- B. Any authorized support agent.
- C. Supervisor and current owner.

**Impact:** Authorization, reservation API, background workers.

**Final decision:** Pending.

---

### D-007 — Atomic Delivery

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** Team A, Team B, Team C

**Question:** Which operations must succeed or fail together during delivery?

**Proposed option:** One database transaction must include:

1. Validate reservation and recipient.
2. Mark reservation as delivered.
3. Mark physical item as delivered.
4. Close the case.
5. Terminate the active assignment.
6. Record the case event.
7. Insert the passenger confirmation message.
8. Persist the delivery receipt.

All operations must commit or roll back together.

**Alternatives:**
- A. Single atomic transaction.
- B. Multiple transactions coordinated by a workflow or saga.

**Impact:** Database transactions, API design, audit history, idempotency.

**Final decision:** Pending.

---

### D-008 — Delivery Receipt Replay

**Priority:** P0  
**Status:** PROPOSED  
**Responsible:** Team A, Security, PM

**Question:** Can the original actor retrieve a delivery receipt after losing access to the case?

**Proposed option:** Permit narrowly scoped receipt retrieval by the original authorized actor without granting access to the complete case or its messages.

**Alternatives:**
- A. Allow original actor to retrieve only their receipt.
- B. Require current case ownership.
- C. Allow supervisor retrieval only.

**Impact:** Authorization, idempotency, receipt API, privacy.

**Final decision:** Pending.

---

## 3. High-Priority Decisions

### D-009 — Current Case Ownership

**Priority:** P1  
**Status:** PROPOSED  
**Responsible:** Team A, Team B

**Question:** How should current ownership be represented?

**Proposed option:** Preserve assignment history in `case_assignments` and maintain a current-owner reference in `cases` only if database consistency with the active assignment is enforced.

**Final decision:** Pending.

### D-010 — Former Agent Access

**Priority:** P1  
**Status:** OPEN  
**Responsible:** Security, Team B

**Question:** What access does a former assigned agent retain?

**Required distinction:**
- Read historical assignment information.
- Read historical case information.
- Read passenger messages.
- Create new messages.
- Modify case state.

**Final decision:** Pending.

### D-011 — AI Conversation Concurrency

**Priority:** P1  
**Status:** PROPOSED  
**Responsible:** Team B

**Question:** What happens when multiple AI requests are started for the same case?

**Proposed option:**
- Persist the passenger message before invoking AI.
- Permit only one active AI turn per case.
- Define behavior for retries, cancellation, reconnects, and late responses.
- AI failure must not delete the original passenger message.

**Final decision:** Pending.

### D-012 — Real-Time Notification Guarantees

**Priority:** P1  
**Status:** PROPOSED  
**Responsible:** Team B, PM

**Question:** Are SSE notifications best-effort or durably delivered?

**Proposed option:** Publish notifications only after database commit. Use a transactional outbox if durable event delivery is a requirement.

**Alternatives:**
- A. Best-effort post-commit publication.
- B. Transactional outbox with retry and delivery tracking.

**Final decision:** Pending.

### D-013 — Authentication Identifier

**Priority:** P1  
**Status:** PROPOSED  
**Responsible:** Team A, PM

**Question:** Should authentication use email or username?

**Finding:** Existing API and database proposals disagree.

**Proposed option:** Use email consistently across API contracts and database design.

**Final decision:** Pending.

### D-014 — Reservation Expiration

**Priority:** P1  
**Status:** PROPOSED  
**Responsible:** Team C, PM

**Question:** Should reservations expire automatically?

**Proposed option:** Do not implement automatic expiration until the expiration duration, worker behavior, cancellation permissions, and race conditions are explicitly specified.

**Final decision:** Pending.

---

## 4. Decision Record Template

Use this template when adding new decisions.

### D-XXX — Decision Title

- **Priority:**
- **Status:**
- **Responsible:**
- **Related issues:**
- **Finding:**
- **Question:**
- **Proposed option:**
- **Alternatives:**
- **Impact:**
- **Final decision:**
- **Approved by:**
- **Approval date:**
- **Documents requiring updates:**

---

## 5. Approval Rules

1. Every decision must have a responsible stakeholder.
2. Technical recommendations must include their trade-offs.
3. Product behavior must be approved by the PM or designated product owner.
4. Security decisions require security review.
5. Database and API changes must be reviewed by their respective technical owners.
6. Approved decisions must be reflected in canonical architecture documents.
7. If a decision changes later, record the reason and update the affected documents.
8. No implementation issue may assume an unresolved critical decision is approved.

## 6. Completion Criteria

- All critical decisions have explicit outcomes.
- All decisions have responsible stakeholders.
- Approved decisions are reflected in canonical documents.
- No conflicting definitions remain across database, API, domain model, and business rules.
- Remaining unresolved decisions are documented as blockers or accepted risks.
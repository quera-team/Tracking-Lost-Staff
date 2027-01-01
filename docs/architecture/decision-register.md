# Architecture Decision Register

**Project:** Tracking Lost Staff
**Baseline branch:** `develop`
**Parent work item:** GitHub Issue #15
**Inputs:** Issues #11 and #14; Backend Security Review dated 2026-12-30; documentation consolidation audit
**Owner:** Project Manager
**Status:** Active decision register; a recommendation is not an approved decision

This register records the current proposal, the recommended direction, and unresolved product choices. A recommendation is not an approved decision.

## Decision authority and governance

**Confirmed authority:** The Project Manager currently also serves as Project Owner; the two roles are held by the same person. The Project Owner has final authority to approve or reject architecture decisions. The Project Manager coordinates decisions and maintains this register. This authority model applies prospectively and does not rewrite historical approval attribution or dates in this register.

### Governance roles

| Role | Responsibilities | Limits | Current assignment |
|---|---|---|---|
| **Project Owner** | Final authority to approve or reject architecture decisions; decides scope and priority trade-offs; accepts residual project and business risks. | May delegate final decision authority only through a dated, scoped delegation recorded in this register. Delegation may not be implied. Risk acceptance does not waive mandatory security or privacy requirements and does not override applicable legal or regulatory obligations. | Project Manager (the same person currently holds both roles). |
| **Project Manager** | Coordinates the decision process; maintains register metadata; ensures proposals contain alternatives, impact analysis, dependencies, acceptance criteria, and evidence; schedules reviewers; records decisions and approval evidence; tracks affected implementation issues; may propose product and business decisions. | The Project Manager role does not by itself approve a decision. Approval must be an explicit Project Owner action recorded in the register. A recommendation is not approval. | The same person currently serving as Project Owner. |
| **Technical Authority** | Provides technical architecture recommendations and reviews; checks consistency with ADRs, canonical API and database contracts, migration paths, concurrency, and testability; may be accountable owner for technical decisions. | Does not replace product and business authority or final Project Owner approval. Must record technical risks and dissent. | UNKNOWN |
| **Security Reviewer** | Reviews decisions affecting authentication, authorization, personal data, AI boundaries, retention, replay, or security-sensitive access; records findings, required mitigations, and blockers. | Review is advisory to the final approver only where no mandatory security or privacy requirement is at issue. Mandatory security and privacy requirements cannot be waived by Project Owner risk acceptance, and legal or regulatory obligations cannot be overridden. Findings, mitigations, and blockers must be recorded. | UNKNOWN |
| **Domain Owner** | Owns domain-specific technical analysis for an assigned module boundary: impact assessment, data and API details, feasibility, implementation implications, and domain tests. | Authority is limited to the assigned domain. Cross-module conflicts escalate to the Project Manager and Technical Authority. | UNKNOWN |
| **Independent Reviewer** | Independently checks that a decision proposal is complete, evidence-based, internally consistent, considers alternatives and trade-offs, records dependencies, and complies with the decision process. | Must not be the accountable owner, proposal author, or final approver for the same decision. Does not replace technical, security, or domain review, and cannot be the sole reviewer for a decision requiring Security Reviewer participation. | UNKNOWN |

**Unassigned roles:** Technical Authority, Security Reviewer, Domain Owners, and decision-level Independent Reviewer remain `UNKNOWN` until explicitly assigned. `UNKNOWN` means no documented assignment and never implies authority. Other participants referenced by individual decisions, such as repository-admin confirmation and operations decisions, also remain `UNKNOWN` unless explicitly assigned.

### Governance rules

1. Each decision must have one accountable owner. If no owner is assigned, record `UNKNOWN`; do not infer ownership from another role.
2. Required technical, product, security, operations, and independent reviews must be recorded as required, completed, not required, or unknown. Use `Not required` only after assessing a reviewer category as not applicable, and use `UNKNOWN` when that assessment has not been established. Waivers of non-mandatory process requirements require a recorded reason and Project Owner approval; mandatory security and privacy requirements are not waivable.
3. The Project Owner may delegate final authority only through a dated written entry in this register that names the delegate, decision IDs or scope, and delegation duration. No delegation beyond the confirmed combination of Project Manager and Project Owner is currently recorded.
4. The Project Owner may approve a decision while also serving as Project Manager. Approval must still be explicit and supported by the required evidence; the Project Manager role alone does not approve a decision.
5. The Independent Reviewer must be distinct from the accountable owner, proposal author, and final approver.
6. Project Owner risk acceptance applies only to residual project and business risks. It does not waive mandatory security or privacy requirements and does not override applicable legal or regulatory obligations. Each acceptance must document the risk, its impact, the mitigation, and the acceptance date.
7. If a required Security Reviewer identifies a blocker, the decision record must show resolution. Project Owner risk acceptance may be recorded only for residual project and business risk and cannot waive mandatory security or privacy requirements or override legal or regulatory obligations.
8. Implementation must not rely on a recommendation before the decision status is `APPROVED`.

### Decision entry structure

The following fields are required for new and updated decisions. The existing 26 entries retain their existing content; fields not present in an existing entry are `UNKNOWN` and must not be inferred until populated through a separate register-maintenance change.

Metadata values have distinct meanings:

- `UNKNOWN`: information has not been established.
- `None identified`: analysis has established no dependency or blocker.
- `Not required`: a reviewer category has been assessed and is not applicable.

| Field | Required | Purpose and content |
|---|---|---|
| **Accountable owner** | Yes | One role, person, or team responsible for preparing and maintaining the decision proposal; `UNKNOWN` if not assigned. |
| **Approval authority** | Yes | Project Owner or a delegate with a dated, scoped delegation recorded in this register. |
| **Required reviewers** | Yes | Technical, product, security, operations, and independent reviewers as applicable, with review status; use `Not required` when a category has been assessed as not applicable and `UNKNOWN` when the assessment has not been established. |
| **Dependencies** | Yes | Decision IDs and relationship such as `blocks`, `depends-on`, or `related`; use `None identified` when analysis establishes no dependency and `UNKNOWN` when not established. |
| **Acceptance criteria** | Yes | Observable criteria, required tests or evidence, and canonical documents that must be updated; `UNKNOWN` until defined. |
| **Decision rationale** | Required for `APPROVED` and `REJECTED`; documented for proposals | Problem, chosen option, alternatives and trade-offs, and why alternatives were not chosen. Existing `Finding`, `Recommendation`, and `Alternatives` content may inform but does not automatically replace this field. |
| **Approval evidence** | Required for `APPROVED` | Link or reference to the approval artifact, approver role, and scope. |
| **Approval date** | Required for `APPROVED` | ISO date (`YYYY-MM-DD`); amendments require their own date and must preserve the original date. |
| **Affected implementation issues** | Yes | Roadmap identifiers such as `I4` or `I7` and GitHub issue numbers; `UNKNOWN` if not mapped. |
| **Open blockers** | Required when blocked or when a blocker is known | Named blocker, dependency, missing evidence, responsible role, and next action; use `None identified` when analysis establishes no blocker and `UNKNOWN` when not established. |

Existing fields—`Priority`, `Status`, `Finding`, `Question`, `Recommendation`, `Alternatives`, `Impacted documents`, and `Approval`—remain part of the entry structure.

Proposed entry template:

```markdown
### D-xxx — Decision title

- **Priority:** P0 | P1 | P2
- **Status:** OPEN | PROPOSED | BLOCKED | APPROVED | REJECTED
- **Accountable owner:** <role/person/team or UNKNOWN>
- **Approval authority:** Project Owner | <recorded delegate and scope>
- **Required reviewers:** <technical, product, security, operations, independent; status; use Not required when assessed as not applicable, UNKNOWN when not established>
- **Dependencies:** <decision IDs and relationship; None identified if analysis establishes none; UNKNOWN if not established>
- **Finding:** ...
- **Question:** ...
- **Recommendation:** ...
- **Alternatives:** ...
- **Decision rationale:** ... (mandatory for APPROVED and REJECTED)
- **Impacted documents:** ...
- **Acceptance criteria:** ... (UNKNOWN until defined)
- **Affected implementation issues:** ... (UNKNOWN if not mapped)
- **Open blockers:** ... (None identified if analysis establishes none; UNKNOWN if not established)
- **Approval:** ...
- **Approval evidence:** ... (mandatory for APPROVED)
- **Approval date:** ... (mandatory for APPROVED; YYYY-MM-DD)
- **Amendments:** ... (preserve original approval record and date)
```

## Status definitions

### Recommendation and proposal terms

- **Working recommendation:** a preliminary recommendation documented for discussion in an `OPEN` entry. It has not been formally submitted for approval and is neither a pending proposal nor an approved decision.
- **Formally submitted proposal:** a recommendation recorded in a `PROPOSED` entry with the required proposal content and metadata, submitted for review and decision. It is not approved and does not authorize implementation.
- **Approved decision:** an entry whose status is `APPROVED` and whose Project Owner or documented delegate approval evidence and date are recorded. Only an approved decision is binding.

### Status values

- `OPEN`: the question is recorded, but no formally submitted proposal has been accepted into the entry. An `OPEN` entry may contain a working recommendation; that recommendation is not a formally submitted proposal and is not approved.
- `PROPOSED`: a formally submitted proposal is recorded but not approved. A proposal is not authority to implement.
- `BLOCKED`: the decision cannot proceed until a named dependency, evidence gap, conflict, or required input is resolved. `BLOCKED` is neither approval nor rejection.
- `APPROVED`: the Project Owner, or a documented delegate, explicitly approved the decision with the required evidence. Only `APPROVED` is binding.
- `REJECTED`: the Project Owner, or a documented delegate, explicitly rejected the proposal. Rationale, date, and evidence must be recorded; rejected proposals remain in the register for traceability.

A working recommendation or formally submitted proposal is never approval. Only an entry whose status is `APPROVED` and whose approval evidence and date are recorded is an approved decision. Do not interpret `OPEN`, `PROPOSED`, or `BLOCKED` entries, or recommendations within them, as approved.

### Status-consistency follow-up

Two `OPEN` entries currently contain existing recommendations, which are treated as working recommendations only: D-001 and D-005. They have not been formally submitted for approval. Their statuses remain unchanged by this governance adoption, and they require a separate status-consistency review. A separate approved register change must either formally submit them as `PROPOSED` or explicitly define why a working recommendation may remain under `OPEN`. Until then, their working recommendations are not proposals pending approval and are not approved decisions.

D-007, D-010, D-014, D-015, D-018, D-019, D-025, and D-026 were subsequently approved by an explicit Project Owner directive dated 2027-01-01; their approval evidence, dates, and residual review-evidence gaps are recorded in § Approval log. Required technical, security, domain, and independent reviewer roles for those eight decisions remain `UNKNOWN` with no documented review evidence; this is recorded as a residual governance gap and must not be represented as completed review.

## Decision review and approval workflow

### Proposal and architecture decision review

Any contributor may raise a decision question or working recommendation with the Project Manager or the accountable owner. The Project Manager records the proposal and ensures an accountable owner is identified. A recommendation becomes a formally submitted proposal only when the register entry is moved to `PROPOSED` through register maintenance; working recommendations in `OPEN` entries are not formally submitted. Architecture decision review checks proposal completeness, alternatives and trade-offs, dependencies, impacted canonical documents, acceptance criteria, and consistency with the ADRs. The accountable owner prepares the proposal; the Technical Authority, Domain Owners, and Independent Reviewer participate as required.

### Technical and security review

Technical and security review is a distinct specialist review:

- Technical Authority and Domain Owners review architecture, API, database schema, concurrency, persistence, migration, and integration impacts.
- Security Reviewer reviews authentication, authorization, privacy, personal data, AI boundaries, retention, replay, delivery access, and security-sensitive operations.
- Required review findings, mitigations, blockers, and any Project Owner risk acceptance must be recorded in the decision entry. Risk acceptance applies only to residual project and business risks, does not waive mandatory security or privacy requirements, does not override applicable legal or regulatory obligations, and must document the risk, its impact, the mitigation, and the acceptance date.

Unassigned reviewer roles are recorded as `UNKNOWN`, and a reviewer category assessed as not applicable is recorded as `Not required`. A decision cannot claim that required technical or security review is complete unless the review is documented.

### Approval, rejection, and amendment

- The Project Owner approves or rejects a decision. Approval requires the decision rationale, impacted documents, dependencies, acceptance criteria, required review evidence, approval evidence, approval date, and affected implementation issues. Residual project and business risks must be explicitly accepted or resolved. Project Owner risk acceptance must document the risk, impact, mitigation, and acceptance date and cannot waive mandatory security or privacy requirements or override applicable legal or regulatory obligations.
- A rejected proposal records the rejected recommendation, rationale, rejecting authority, date, evidence, and whether the question is closed, deferred, or superseded. It remains in the register.
- An approved decision must not be overwritten. Changes require a dated amendment or successor decision that references the original decision, records the changed scope and reason, completes required reviews, and obtains Project Owner approval while preserving the original approval record and date. Material reversals require a superseding decision.

### Independent human Pull Request review and AI review

Independent human Pull Request review, as required by `.github/GITFLOW.md` §4 and §8, is separate from architecture decision review and technical or security review. A decision approval does not waive the Pull Request requirement, and Pull Request approval does not approve a decision. The Pull Request reviewer must be an independent human other than the Pull Request author; authors cannot approve or merge their own Pull Requests.

AI-agent review is advisory only. It cannot replace architecture decision review, technical or security review, independent human Pull Request review, or final Project Owner approval.

## Decisions

Legacy-entry note: the entries below predate the decision-entry structure above. Their existing content is preserved. Metadata fields not present in an entry are `UNKNOWN` and must not be inferred; populate them only through a separate approved register-maintenance change.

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
- **Status:** APPROVED
- **Finding:** Atomic delivery is specified, but the business meaning of “delivered” and proof requirements were open.
- **Question:** Does delivery mean the agent physically hands the item to the passenger, or does the passenger also need to confirm receipt? Is proof or signature required?
- **Recommendation:** For v1, define delivery as a recorded physical handoff confirmed by the authorized agent; do not collect signature or proof unless the product requires it.
- **Alternatives:** (A) agent records handoff; (B) passenger confirms receipt; (C) both parties confirm with optional proof.
- **Decision rationale:** Option A (agent-recorded physical handoff) was chosen for v1 because it matches atomic delivery without adding signature or proof collection. Options B and C add passenger-confirmation or proof requirements not demanded by the product.
- **Impacted documents:** `business-rules.md`, `api-contracts.md`, `domain-model.md`, `database-design.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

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
- **Status:** APPROVED
- **Finding:** JWT access tokens are required; the approved refresh mechanism is a rotating opaque refresh token.
- **Recommendation:** Short-lived signed access JWT plus opaque, random refresh token stored hashed server-side, rotated on use, with reuse detection and revocation. Deliver the refresh token in a Secure, HttpOnly, SameSite cookie if the deployment and browser model support it.
- **Alternatives:** Rotating opaque refresh token; JWT refresh token with server-side revocation; server-side session.
- **Decision rationale:** Option A (rotating opaque refresh token stored hashed server-side) was chosen because it provides server-side revocation and reuse detection without exposing a signed refresh credential to clients. A JWT refresh token with server-side revocation and a server-side session were not chosen because they add token-validation or session-state complexity without matching the approved baseline. Cookie delivery remains conditional on deployment and browser support.
- **Impacted documents:** `api-contracts.md`, `domain-model.md`, `database-design.md`, `architecture-decisions.md`, `security-requirements.md`, `product-requirements.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

### D-011 — Authentication identifier

- **Priority:** P1
- **Status:** PROPOSED
- **Accountable owner:** UNKNOWN
- **Approval authority:** Project Owner (currently the same person as the Project Manager)
- **Required reviewers:** Technical Authority (UNKNOWN); Security Reviewer (UNKNOWN); Domain Owners — identity/auth/trips and consuming case/support modules (UNKNOWN); Independent Reviewer (UNKNOWN); Project Manager coordinates the proposal. No required review is complete.
- **Dependencies:** D-022 `coordinates-with` (identifier field name and vocabulary); D-010 `related` (token/session flow consumes the identifier); D-021 `related` (`users` schema and constraints must align). Roadmap I4 depends on D-011 resolution.
- **Finding:** The canonical API and domain baseline use normalized email. Historical database proposals used a different login identifier and are archived.
- **Question:** Should the authentication identifier be normalized unique email, username, or both?
- **Recommendation:** Use normalized unique email consistently as the sole authentication identifier. Do not add a `username` field or dual-identifier login path unless a successor decision approves it.
- **Proposed email normalization specification (deterministic):**
  - **Length/representation units (D11-01):** Email length limits are measured in octets where the relevant standards define them in octets. The local-part limit is 64 octets. The DNS-domain limit is 255 octets on the wire (including length bytes) and 253 octets in textual ASCII form without a trailing root dot. The complete canonical email address limit is 254 octets, measured on the ASCII canonical address after IDNA conversion (`local-part + "@" + ASCII-domain`), consistent with the RFC 5321 SMTP mailbox limit. Validation stages use Unicode text for parsing/NFC/IDNA input; octet limits are applied to the resulting ASCII local part and ASCII A-label domain, and the 254-octet limit is applied to the final ASCII canonical address. Before IDNA conversion, reject a trimmed input whose UTF-8 octet length is greater than 320 octets as a deterministic oversized-input guard; this guard does not replace the post-conversion ASCII limits.
  - **Validation and normalization order (D11-02):**
    1. Input must be a single Unicode string. Trim only leading/trailing ASCII whitespace (`U+0020`, `U+0009`, `U+000A`, `U+000D`). Reject non-string values, empty results, NUL, C0/C1 control characters, any remaining ASCII/Unicode whitespace, and inputs whose trimmed UTF-8 octet length exceeds 320.
    2. Apply Unicode NFC to the trimmed value. Require exactly one `@` separating a non-empty local part and non-empty domain. Reject display-name forms, comments, quoted local parts, domain literals, leading/trailing/consecutive dots in either part, and any other RFC 5322 source-route/obsolete syntax.
    3. Local part (Unicode/ASCII validation stage): require an RFC 5322 dot-atom local part using `atext` characters and single internal dots only; reject non-ASCII local-part characters in v1. Lowercase ASCII A-Z to a-z. The resulting ASCII local part must be 1 to 64 octets.
    4. Domain (Unicode input to ASCII canonical form): split the NFC domain by `.` into non-empty labels (minimum two labels). Apply IDNA2008 with UTS #46 non-transitional processing to each label in order; reject disallowed/mapped-invalid characters, invalid Punycode, check-hyphen/contextual-rule failures, empty labels, labels that begin or end with `-`, and any label whose resulting ASCII A-label exceeds 63 octets. Lowercase the resulting A-labels.
    5. Assemble the ASCII domain as A-labels joined by `.`. Require the textual ASCII domain to be 1 to 253 octets and the DNS-wire representation to be <= 255 octets (including length bytes); reject otherwise.
    6. Assemble canonical form as `canonical-local + "@" + canonical-ascii-domain` (ASCII only). Require the complete canonical address to be <= 254 octets. Store only this canonical ASCII form in `users.email` and compare only canonical forms for uniqueness and login.
  - **Application vs. PostgreSQL enforcement (D11-03):** The application layer owns one shared deterministic normalization function and uses it for registration, account updates, uniqueness checks, and login lookup. The application enforces the complete D-011 normalization specification before persistence or authentication comparison. PostgreSQL is the authoritative duplicate-identity protection mechanism: it enforces uniqueness on the stored canonical `email` (UNIQUE constraint/index) and rejects non-lowercase stored values via `CHECK (email = lower(email))`. `CHECK (email = lower(email))` is a storage invariant only; it does not independently enforce the complete normalization specification (it does not validate IDNA2008/UTS #46 processing, A-label conversion, label/octet limits, dot-atom syntax, whitespace/control-character rejection, NFC handling, or full canonicalization). Application pre-checks are convenience only and are not sufficient.
  - **Authentication error and validation boundary (D11-04):** Registration and account-update requests are account-management operations: they validate input and return normal request-validation errors (for example malformed email, missing fields, or policy violations) without exposing database internals or another account's stored data. Login is an authentication operation: after the login endpoint receives a request, malformed email syntax/normalization failure, unknown email, wrong password, and disabled account all produce the same generic `401` authentication failure response with the same message shape and no account-existence signal. Request-shape validation that can be rejected before credential authentication begins (for example missing JSON body, wrong field types, or syntactically invalid request envelope) may return a normal `400` validation response, but it must not perform account lookup or disclose account state. The implementation must not branch observable login response content, status, or error code by malformed/unknown/wrong-password/disabled-account cases; timing/rate-limit controls must also avoid creating an account-enumeration oracle.
- **Alternatives:** (A) normalized unique email — lowest migration cost and matches the existing domain, API, product, and roadmap baseline; requires a deterministic normalization rule and email privacy controls. (B) username — adds username lifecycle, uniqueness, impersonation, rename, and recovery policy while email is still needed for contact; no documented product requirement justifies it. (C) both email and username — highest schema, API, security, recovery, and migration complexity with ambiguous login resolution.
- **Decision rationale:** Email is already the only identifier integrated across the canonical domain, API, product, architecture, security, and roadmap documents. Username and dual-identifier options add substantial contract and migration risk without a documented product need. Approval is still conditional on the normalization specification, PostgreSQL uniqueness proof, and security review.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `product-requirements.md`, `business-rules.md`, `security-requirements.md`, `testing-strategy.md`.
- **Acceptance criteria:**
  - **Decision Approval (required for `APPROVED` status):**
    1. Canonical active documents consistently name `email` as the sole authentication identifier and contain no active `username` field, column, or endpoint; archived aliases remain non-normative.
    2. The deterministic normalization specification above defines validation order, octet limits, PostgreSQL uniqueness enforcement, and the registration/account-update vs. login error boundary, with alternatives and dependencies recorded.
    3. D-011 has separate Project Owner approval evidence and date, cross-references D-022 without combining approval records, and has no unresolved approval blocker.
  - **Human Review Evidence (required for `APPROVED` status):**
    4. Required technical, security, domain, and independent review evidence is recorded before approval; AI-assisted analysis is advisory only and never substitutes for human review.
  - **Implementation Conformance (required before claiming implementation complete; not a decision-approval gate):**
    5. The deterministic normalization specification above is implemented as one shared function used by every create/update path, uniqueness check, and login lookup.
    6. PostgreSQL integration tests prove that `users.email` rejects duplicate normalized values, including inputs differing only by surrounding ASCII whitespace, ASCII case, Unicode NFC/IDN mapping, and concurrent inserts; at most one account succeeds.
    7. Unit tests cover trimming, case variants, NFC and IDNA/A-label mapping (including A-label octet limits and post-conversion ASCII domain/total-address limits), malformed addresses, missing or multiple `@`, control characters, embedded whitespace, empty labels, leading/trailing/consecutive dots, hyphen-edge labels, Unicode local-part rejection, and length bounds (64-octet local part, 63-octet label, 253-octet textual ASCII domain / 255-octet DNS-wire limit, 254-octet complete canonical address).
    8. `POST /api/v1/auth/login` accepts `{ email, password }`. After login processing begins, it applies the same normalization and returns the same generic `401` shape without database details for malformed/unnormalizable email, unknown email, wrong password, and disabled-account attempts. Request-shape validation that occurs before credential authentication (e.g. malformed JSON or wrong field types) may return `400` but must not perform account lookup or disclose account state.
    9. Security tests verify password hashing, active-user and current-role checks, login/refresh rate limiting, and absence of plaintext passwords, tokens, credentials, or unnecessary email PII in logs and unauthorized DTOs.
  - **Integration / Delivery (required before release):**
    10. Canonical documents are updated consistently through reviewed Pull Requests, and affected implementation issues pass independent human review and CI test gates.
- **Affected implementation issues:** I4 directly; I5 and subsequent authenticated modules consume the identifier contract.
- **Open blockers:** Technical Authority, Security Reviewer, Domain Owners, and Independent Reviewer are `UNKNOWN`; required review evidence is not recorded; Project Owner approval is not recorded.
- **Approval:** Pending required reviews and Project Owner approval; status remains `PROPOSED`.
- **Approval evidence:** None recorded.
- **Approval date:** None recorded.
- **Amendments:** None.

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
- **Status:** APPROVED
- **Finding:** The API contract defines AI streaming; architecture documents did not fully define whether case or assignment updates also require real-time delivery or how reconnect cursors work.
- **Recommendation:** V1 SSE supports AI turns and persisted event or message IDs. Do not promise durable delivery of all case updates until cursor retention and replay semantics are specified.
- **Alternatives:** AI-only SSE; AI plus case events; separate event stream for all case updates.
- **Decision rationale:** V1 SSE is scoped to AI turns with persisted event or message IDs. AI plus case events and a separate all-updates event stream were not chosen because cursor retention and replay semantics are not specified.
- **Impacted documents:** `api-contracts.md`, `architecture-decisions.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

### D-015 — Transactional outbox

- **Priority:** P1
- **Status:** APPROVED
- **Finding:** Existing documents allow post-commit best-effort notifications or an outbox if guaranteed delivery is required.
- **Recommendation:** Do not add an outbox in the first implementation slice unless product requirements demand durable notification delivery. Database state remains authoritative; notifications are emitted after commit.
- **Alternatives:** (A) best-effort post-commit events; (B) transactional outbox with retry and idempotent consumers.
- **Decision rationale:** Option A (best-effort post-commit events, no outbox in the first slice) was chosen to avoid outbox retry and consumer-idempotency complexity without a durable-delivery requirement. Option B remains available if product requirements later demand durable notification delivery.
- **Impacted documents:** `database-design.md`, `business-rules.md`, `architecture-decisions.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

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
- **Status:** APPROVED
- **Finding:** The canonical baseline uses `AI_ACTIVE`, `WAITING_FOR_AGENT`, `IN_PROGRESS`, and `CLOSED`; v1 lifecycle and duplicate-case direction are set by this decision, while an explicit transition table is required before implementation.
- **Recommendation:** Define an explicit transition table before implementation. For v1, prefer terminal `CLOSED` with no reopen; a new report creates a new case. Do not add a uniqueness constraint on passenger, trip, or item until duplicate-report policy is decided.
- **Alternatives:** Reopen existing case; create new case; allow both with explicit duplicate detection.
- **Decision rationale:** Terminal `CLOSED` with a new case per new report was chosen for v1 to keep lifecycle transitions simple. Reopening and combined duplicate detection were not chosen without a concrete duplicate-report policy; no passenger/trip/item uniqueness constraint is added before that policy is decided.
- **Impacted documents:** `business-rules.md`, `domain-model.md`, `database-design.md`, `api-contracts.md`, `product-requirements.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

### D-019 — Support-agent workload and supervisor role

- **Priority:** P1
- **Status:** APPROVED
- **Finding:** The role model currently includes only `PASSENGER` and `SUPPORT_AGENT`; agent case-count limits and supervisor override are unspecified.
- **Recommendation:** Keep only the two current roles in v1. Do not add a supervisor or administrator role or case workload limit without a concrete requirement.
- **Alternatives:** Add supervisor; add configurable workload limits.
- **Decision rationale:** Keeping only `PASSENGER` and `SUPPORT_AGENT` matches the canonical role baseline. Supervisor/administrator roles and configurable workload limits were not chosen without a concrete product requirement.
- **Impacted documents:** `domain-model.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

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
- **Accountable owner:** UNKNOWN
- **Approval authority:** Project Owner (currently the same person as the Project Manager)
- **Required reviewers:** Technical Authority (UNKNOWN); Security Reviewer (UNKNOWN); Domain Owners — identity/auth/trips, cases/support, and inventory/reservations/delivery (UNKNOWN); Independent Reviewer (UNKNOWN); Project Manager coordinates the proposal. No required review is complete.
- **Dependencies:** D-011 `coordinates-with` (authentication identifier choice and normalization; D-022 does not separately decide it); D-021 `related` (schema baseline and constraint approval); D-005, D-009, D-018, D-019, and D-026 `related` (D-018, D-019, and D-026 are approved in § Approval log; D-005 and D-009 remain open; any resulting vocabulary change requires a D-022 amendment or successor). Affects roadmap issues I4 and I7–I16.
- **Finding:** Documents used competing role names, authentication identifiers, item references, owner pointers, and status sets.
- **Recommendation:** Adopt the following as the single canonical vocabulary for naming and current baseline value sets:
  - `user_role`: `PASSENGER`, `SUPPORT_AGENT`
  - `case_status`: `AI_ACTIVE`, `WAITING_FOR_AGENT`, `IN_PROGRESS`, `CLOSED`
  - `case_priority`: `NORMAL`, `HIGH`, `URGENT`
  - `message_sender_type`: `PASSENGER`, `AGENT`, `AI`, `SYSTEM`
  - `message_delivery_state`: `PENDING`, `COMPLETED`, `FAILED`, `CANCELLED`
  - `reservation_status`: `ACTIVE`, `CANCELLED`, `DELIVERED`
  - `case_item_match_status`: `CANDIDATE`, `CONFIRMED`, `REJECTED`
  - `model_run_status`: `QUEUED`, `RUNNING`, `COMPLETED`, `STOPPED`, `FAILED`
  - `summary_review_status`: `DRAFT`, `APPROVED`, `REJECTED`
  - `actor_type`: `PASSENGER`, `AGENT`, `AI`, `SYSTEM`
  - `case_event_type`: `CASE_CREATED`, `ASSIGNED`, `TRANSFERRED`, `STATUS_CHANGED`, `RESERVATION_CREATED`, `RESERVATION_CANCELLED`, `DELIVERY_COMPLETED`, `MESSAGE_ADDED`, `DRIVER_REPORT_LINKED`, `CASE_CLOSED`
  - `item_event_type`: `ITEM_CREATED`, `REPORT_LINKED`, `REPORT_UNLINKED`, `ITEMS_MERGED`, `ITEM_WITHDRAWN`, `ITEM_REVIEW_UPDATED`
  - Canonical field and table names: `email`, `assigned_agent_id`, `found_item_id`, `case_assignments`, `case_item_matches`, `item_events`, `idempotency_records`, and `CaseAssignment` for domain history.
  - Archived names (`OPERATOR`, `username`, `current_operator_id`, `item_id`, `operation_requests`) are historical aliases only and must not be active schema, API, domain, or event names.
  - **Actor vs. message-sender semantics (D22-01):** `message_sender_type` identifies who authored a `Message` row (conversation sender). `actor_type` identifies who caused a `CaseEvent` row (audit/event actor). They are separate concepts with separate columns and must not be treated as interchangeable, even though the current baseline value sets overlap. `AGENT` is a message/actor type value used in those fields; `SUPPORT_AGENT` is a `user_role` value for `users.role` and must not appear in `message_sender_type` or `actor_type`.
  - **CaseEventPublic metadata contract (D22-02, Option B — minimal/deferred):** `CaseEventPublic.metadata` is an optional allow-listed object, not an arbitrary JSON payload. Baseline contract: `metadata` may be omitted or be an object containing only `schema_version` (required integer when metadata is present, currently `1`) and no other keys until an event-specific metadata schema is approved by a reviewed successor decision/contract amendment. Producers must not emit unvalidated or undocumented keys. Consumers must ignore unknown keys only after a future schema-version bump is approved; for `schema_version: 1` unknown keys are invalid. Public metadata must never contain internal-note bodies, driver-private fields, credentials/tokens/passwords, raw prompt/model secrets, or unnecessary personal information. Event-specific metadata fields (e.g. assignment IDs, delivery references) are deferred; when needed they must be added via an explicit reviewed contract amendment that defines allowed keys, types, event applicability, and privacy classification.
  - Scope limit: D-022 fixes names and the current baseline value sets only. It does not decide reservation expiry/status changes (D-005), owner-pointer/history semantics (D-009), case lifecycle transitions/reopening (D-018, approved separately), future supervisor/workload roles (D-019, approved separately), schema approval (D-021), match-required-for-reservation policy (D-026, approved separately), or the authentication identifier (D-011). Defining a status/event value does not authorize a lifecycle transition into or out of that status. Any later change to names or value sets requires a dated amendment or successor decision.
- **Alternatives:** (A) adopt the canonical vocabulary above — matches the consolidated domain, database, API, and test baselines and avoids renaming. (B) restore `OPERATOR` and `username` — requires broad renaming of roles, columns, DTOs, events, constraints, and tests; conflicts with the email baseline. (C) support both names — creates dual vocabulary, alias ambiguity, and migration/validation risk. (D) defer vocabulary until implementation — blocks shared contracts and invites incompatible module naming.
- **Decision rationale:** The consolidated canonical documents already use this vocabulary across domain, database, API, business rules, security, and testing. Adopting it has the lowest migration cost and avoids dual-name ambiguity. The main risk is freezing value sets before related semantic decisions are resolved, so D-022 must be scoped to naming/current-baseline vocabulary and require amendments for later changes.
- **Impacted documents:** `domain-model.md`, `database-design.md`, `api-contracts.md`, `business-rules.md`, `product-requirements.md`, `testing-strategy.md`, `security-requirements.md`.
- **Acceptance criteria:**
  - **Decision Approval (required for `APPROVED` status):**
    1. `database-design.md` contains one canonical vocabulary section matching the list above, and no active canonical document uses an archived alias as an active field, table, role, event, or API name.
    2. Every vocabulary-backed PostgreSQL column in the 17-table baseline has an explicit `CHECK` constraint requirement (or equivalent documented constraint): `users.role`; `cases.status` and `cases.priority`; `case_assignments.end_reason` only if/when a vocabulary is approved (otherwise no enum constraint is implied); `messages.sender_type` and `messages.delivery_state`; `case_item_matches.status`; `reservations.status`; `model_runs.status`; `chat_summaries.review_status`; `case_events.actor_type` and `case_events.event_type`; and `item_events.event_type`. Any vocabulary-backed column not listed requires explicit disposition in the design doc. No undocumented exception.
    3. D-022 records that D-005, D-009, D-018, D-019, D-021, and D-026 remain governed by their own decisions; defining a status value does not authorize a transition. Any vocabulary change resulting from them requires an amendment or successor decision.
    4. D-011 and D-022 have separate Project Owner approval evidence and dates, cross-reference each other, and D-022 does not create a second authentication-identifier rule.
  - **Human Review Evidence (required for `APPROVED` status):**
    5. Required technical, security, domain, and independent review evidence is recorded before approval; AI-assisted analysis is advisory only and never substitutes for human review.
  - **Implementation Conformance (required before claiming implementation complete; not a decision-approval gate):**
    6. Every required vocabulary-backed PostgreSQL column enforces its `CHECK` (or equivalent documented) constraint, and PostgreSQL integration tests reject out-of-vocabulary values for each constrained column and accept every listed value.
    7. API contract tests/schema snapshots confirm exact enum values for user roles, case status/priority, message sender/delivery state, match/reservation status, actor/event types, and the `CaseEventPublic` metadata baseline (`schema_version`-only when present; no undocumented keys).
    8. `CaseEventPublic` is explicitly defined with allow-listed top-level fields and a minimal metadata contract (D22-02 Option B). Public event payloads never expose internal-note or driver-private fields.
  - **Integration / Delivery (required before release):**
    9. Canonical documents are updated consistently through reviewed Pull Requests, and affected implementation issues pass independent human review and CI test gates.
- **Affected implementation issues:** I4 and I7–I16 consume the vocabulary; schema constraints are implemented with I3–I4 and subsequent module migrations.
- **Open blockers:** Technical Authority, Security Reviewer, Domain Owners, and Independent Reviewer are `UNKNOWN`; required review evidence is not recorded; D-011 identifier coordination and Project Owner approval are not recorded.
- **Approval:** Pending required reviews, D-011 coordination, and Project Owner approval; status remains `PROPOSED`.
- **Approval evidence:** None recorded.
- **Approval date:** None recorded.
- **Amendments:** None.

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
- **Status:** APPROVED
- **Finding:** The repository has a physical-view deployment description but no deployment, environment, backup, retention, or operational runbook.
- **Recommendation:** Create `docs/development/deployment.md` only after deployment target, environment ownership, backup and retention, and operational requirements are approved.
- **Alternatives:** Document deployment in README; defer until implementation; use an external operations runbook.
- **Decision rationale:** Deferring `docs/development/deployment.md` until deployment target, environment ownership, backup/retention, and operational requirements are approved avoids inventing operational commitments. Documenting deployment in README or an external runbook was not chosen because the authoritative deployment record is not yet defined.
- **Impacted documents:** `README.md`, `docs/development/`, `architecture-decisions.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

### D-026 — Match requirement for reservation

- **Priority:** P1
- **Status:** APPROVED
- **Finding:** The canonical baseline models `CaseItemMatch` and accepts an optional `match_id` on a reservation; this decision requires a confirmed match when the matching workflow is active.
- **Question:** Must every reservation reference a confirmed `CaseItemMatch`?
- **Recommendation:** Require a confirmed match when the matching workflow is active; allow an explicit product exception only if the PM approves reservation without a match.
- **Alternatives:** (A) confirmed match mandatory; (B) optional match; (C) match optional for some item categories.
- **Decision rationale:** Option A as scoped (confirmed match required while the matching workflow is active, with an explicit PM-approved product exception) was chosen to prevent unmatched reservations in the normal workflow. Unrestricted optional matches and category-based exceptions were not chosen because they weaken the confirmation safeguard without a concrete product requirement.
- **Impacted documents:** `business-rules.md`, `api-contracts.md`, `domain-model.md`, `database-design.md`, `product-requirements.md`, `testing-strategy.md`.
- **Approval:** Approved by the Project Owner (Repository user) on 2027-01-01; see § Approval log. Required technical, security, domain, and independent review evidence is not recorded (`UNKNOWN`).
- **Approval evidence:** Explicit PO approval in before-merge harmonization review (Repository user directive, 2027-01-01); see § Approval log.
- **Approval date:** 2027-01-01
- **Review evidence status:** Required reviews `UNKNOWN` / not recorded (residual governance gap; not waived).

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
| D-007 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (physical handoff confirmed by authorized agent; no signature/proof in v1). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-010 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (short-lived signed access JWT plus hashed, rotating opaque refresh token with reuse detection/revocation; cookie delivery conditional). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-014 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (v1 SSE for AI turns with persisted event/message IDs; no durable delivery promise for all case updates). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-015 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (no outbox in first slice unless durable delivery is required; post-commit notifications). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-018 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (v1 terminal `CLOSED`, no reopen; explicit transition table required before implementation). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-019 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (only `PASSENGER` and `SUPPORT_AGENT` in v1; no supervisor/workload limit). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-025 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (defer deployment runbook until deployment/environment/backup/retention/operations requirements are approved). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-026 | APPROVED | Repository user | 2027-01-01 | Explicit PO approval in before-merge harmonization review (confirmed match required when matching workflow is active; explicit PM product exception only). Required reviews `UNKNOWN` / not recorded (residual governance gap). |
| D-001, D-005 | OPEN | — | — | Working recommendations only; not formally submitted for approval. |
| D-002, D-003, D-004, D-006, D-008, D-009, D-011, D-012, D-013, D-016, D-017, D-021, D-022, D-024 | PROPOSED | — | — | Coordinated proposals prepared for review; required reviews and Project Owner approval not recorded. |

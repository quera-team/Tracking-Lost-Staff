# Governance Proposal: Architecture Decision-Making for Tracking-Lost-Staff

> **Historical proposal — non-normative (archived).** This file was moved from the repository root to `docs/archive/governance/` before merge. Its analysis predates the confirmed authority model recorded in [decision-register.md § Decision authority and governance](../../architecture/decision-register.md#decision-authority-and-governance): the Project Manager currently also serves as Project Owner (same person, conceptually distinct roles), and Technical Authority, Security Reviewer, Domain Owners, and the decision-level Independent Reviewer remain `UNKNOWN`. Statements in this proposal that treat PO/PM identity or delegation as unresolved, and its stage-specific implementation gate (§F.9), are historical and are superseded by [README.md §10](../../README.md#10-documentation-authority), [decision-register.md](../../architecture/decision-register.md), and [implementation-roadmap.md](../../development/implementation-roadmap.md). Do not use this proposal as implementation or approval authority.

**Task:** WP1 governance follow-up to WP1.1 — P0 Decision Inventory  
**Mode:** Proposal report. This document does not modify the decision register, decision statuses, canonical architecture documents, branches, commits, issues, or pull requests.  
**Evidence base:** `docs/architecture/decision-register.md`, `docs/architecture/architecture-decisions.md`, `.github/GITFLOW.md`, `README.md`, `docs/development/implementation-roadmap.md`, `docs/development/multi-agent-workflow.md`, `docs/architecture/security-requirements.md`, and the other canonical architecture documents.  
**Important:** This document distinguishes **existing documented rules** from **proposed governance changes**. Proposed roles are role categories, not assumptions about who currently holds them.

---

## A. Decision Authority Model

### A.1 Existing documented rules

| Existing rule | Evidence | Current implication |
|---|---|---|
| The Project Manager is the owner of the decision register. | `docs/architecture/decision-register.md` header | PM maintains the register, but per-decision accountability is not assigned. |
| `APPROVED` requires explicit approval by “the project owner.” | `docs/architecture/decision-register.md` §“Status definitions” | “Project Owner” is referenced but not identified or defined separately from “repository user” or PM. |
| D-020 and D-023 are approved by the “repository user”; D-020’s 2026-12-31 amendment is approved by the Project Manager. | `docs/architecture/decision-register.md` §“Approval log” | There is no documented delegation linking repository user, Project Manager, and project owner. |
| Individual decisions name approval requirements such as “Pending PM decision,” “Pending technical decision,” “Pending PM and security decision,” and “Pending PM and technical review.” | `docs/architecture/decision-register.md` individual entries | Approval requirements exist, but per-decision owners and named reviewers do not. |
| The Project Manager prioritizes work, approves requirements and acceptance criteria, coordinates shared architecture and API/database contracts, and resolves cross-module conflicts. | `docs/architecture/architecture-decisions.md` ADR-010 | PM has important coordination responsibilities, but the register’s `APPROVED` definition still names the project owner. |
| Module boundaries are documented for identity/trips, cases/support/AI, and inventory/reservations/delivery. | `docs/architecture/architecture-decisions.md` ADR-010 | Boundaries exist, but no named Domain Owners are assigned. |
| Pull requests require an independent human reviewer other than the author; authors cannot approve or merge their own PRs; AI reviews are advisory. | `.github/GITFLOW.md` §4, §8 | There is PR-level independence, but no decision-level Independent Reviewer role. |
| Approval map and canonical document authorities are in README §10; unresolved decisions are tracked only in the register. | `README.md` §10–§11; `docs/architecture/architecture-decisions.md` §“Decision governance” | Single-authority documentation is established; decision governance roles remain incomplete. |

**Current gap:** The repository does not currently define or assign:
- a distinct Project Owner role;
- a decision-level Technical Authority;
- a decision-level Security Reviewer;
- named Domain Owners;
- a decision-level Independent Reviewer;
- per-decision accountable owners;
- documented delegation from Project Owner to PM or another role.

### A.2 Proposed authority model

This is a **proposal**. Existing documents and statuses remain unchanged unless formally adopted.

| Role | Proposed authority and responsibilities | Proposed limits | Existing basis / status |
|---|---|---|---|
| **Project Owner** | Final business and project decision authority. Approves `APPROVED` or `REJECTED` outcomes, scope/priority trade-offs, and risk acceptance. May delegate authority only through an explicit written delegation recorded in the register with scope and date. | Cannot delegate by implication. Delegation must identify the delegate, decision scope, and expiry/review date. Existing approvals remain as recorded until governance adoption. | “Project owner” is named in the status definition but has no assigned identity or delegation record. **Clarification proposed.** |
| **Project Manager** | Coordinates the decision process; maintains register metadata; ensures proposals have alternatives, impact analysis, dependencies, acceptance criteria, and evidence; schedules reviewers; records decisions; tracks affected implementation issues; proposes product/business decisions. | Does not unilaterally approve a decision unless the Project Owner has recorded explicit delegation. Cannot substitute a recommendation for approval. | PM is already register owner and coordination authority under ADR-010; explicit register-maintenance and proposal-coordination duties are **proposed clarifications**. |
| **Technical Authority** | Provides technical architecture recommendation and review; assesses consistency with ADRs, canonical API/database contracts, migration paths, concurrency, and testability; may be accountable owner for technical decisions. | Does not replace product/business authority or final Project Owner approval. Must record technical risks and dissent. | No decision-level Technical Authority is currently named. **Proposed role.** |
| **Security Reviewer** | Mandatory security and privacy review for decisions affecting authentication, authorization, personal data, AI boundaries, retention, replay, or security-sensitive access. Records findings, required mitigations, and blockers. | Review is advisory to the final approver except where canonical security requirements establish non-waivable invariants; any risk acceptance must be explicit and recorded. | Security requirements exist in `docs/architecture/security-requirements.md`; no named decision-level Security Reviewer exists. **Proposed role.** |
| **Domain Owner** | Owns domain-specific technical analysis for an assigned module boundary: impact assessment, data/API details, feasibility, implementation implications, and domain tests. | Domain Owner authority is limited to their assigned domain; cross-module conflicts escalate to PM and Technical Authority. | ADR-010 defines module boundaries but assigns no named Domain Owners. **Proposed role.** |
| **Independent Reviewer** | Independently checks that a decision proposal is complete, evidence-based, internally consistent, considers alternatives and trade-offs, records dependencies, and complies with the decision process. Must not be the accountable owner, proposal author, or final approver for the same decision. | Does not replace domain/security/technical review or final approval. Cannot be the sole reviewer for a security decision requiring Security Reviewer participation. | `.github/GITFLOW.md` establishes independent PR review only, not decision review. **Proposed role.** |

### A.3 Proposed governance controls

1. **One accountable owner per decision.** The register must name one role and, where assigned, one person/team.
2. **Final approval is explicit.** Project Owner is the default final approver. Any delegation must be recorded in the register and scoped to specific decisions or categories.
3. **Reviewers are recorded as required or completed.** Required technical, product, security, operations, and independent reviews must be listed; waivers require a recorded reason and approver.
4. **Unknown is not implied authority.** `UNKNOWN` means no documented assignment; it must not be interpreted as PM, Project Owner, or any other default authority.
5. **Security review cannot be silently skipped.** If a required Security Reviewer identifies a blocker, the decision record must show resolution or explicit Project Owner risk acceptance.
6. **No self-approval by accountable owner or independent reviewer.** The accountable owner may propose and recommend, but final approval remains with the Project Owner or documented delegate. The Independent Reviewer must be distinct from both.
7. **Existing approvals are preserved.** D-020 and D-023 remain `APPROVED` as recorded unless formally revisited; their authority mapping should be documented, not silently overwritten.

---

## B. Decision Ownership Matrix

### B.1 Notation

- `UNKNOWN` = no documented evidence currently available.
- `PROP:` = proposed assignment under Section A, not a current fact.
- Role abbreviations:
  - `PM` = Project Manager
  - `PO` = Project Owner
  - `TA` = Technical Authority
  - `SR` = Security Reviewer
  - `DO[...]` = Domain Owner for the named module boundary
  - `IR` = Independent Reviewer
  - `Prod` = product/business reviewer
  - `Sec` = security reviewer
  - `Ops` = operations reviewer

**Approval ambiguity note:** For unresolved decisions whose entry says “Pending PM decision” but whose status definition says “project owner” approves, the final approval authority is marked `UNKNOWN` currently, with `PROP: Project Owner`. This preserves both documented statements without inventing a delegation.

**Global note for all rows:** `Independent Reviewer` is `UNKNOWN` currently because no decision-level Independent Reviewer exists; `PROP: IR` reflects this proposal. `.github/GITFLOW.md` §4/§8 separately requires an independent human PR reviewer for repository changes.

### B.2 Complete 26-decision matrix

| ID | Priority | Current status | Accountable decision owner | Final approval authority | Required technical reviewers | Required product/security/operations reviewers | Independent reviewer | Missing assignments |
|---|---:|---|---|---|---|---|---|---|
| **D-001** Trip association | P0 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Identity/trips, Cases]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |
| **D-002** Case/item cardinality | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases, Inventory/reservations]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |
| **D-003** Multiple cases per item | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases, Inventory/reservations]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |
| **D-004** Physical-item identity | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Inventory/matching/reservations]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |
| **D-005** Reservation expiration | P0 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Inventory/reservations]` | `UNKNOWN; PROP: Prod: PM; Sec: not required; Ops: UNKNOWN (needed if TTL/worker selected)` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; Ops participant if TTL; IR; approval mapping |
| **D-006** Cancellation authority | P1 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases, Inventory/reservations]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; Prod reviewer; IR; approval mapping |
| **D-007** Meaning of delivery | P0 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Inventory/delivery, Cases]` | `UNKNOWN; PROP: Prod: PM; Sec: SR if proof/signature/personal data collected; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; conditional SR; IR; approval mapping |
| **D-008** Receipt replay | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Inventory/delivery, Identity/auth]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; Prod reviewer; IR; approval mapping |
| **D-009** Current owner representation | P0 | PROPOSED | `UNKNOWN; PROP: TA` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/support, Shared persistence]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; PM/SR participants; IR; approval mapping |
| **D-010** Auth/refresh scheme | P0 | OPEN | `UNKNOWN; PROP: TA` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Identity/auth]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: UNKNOWN (deployment/browser input; role undefined)` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; PM/SR; Ops participant; IR; approval mapping |
| **D-011** Authentication identifier | P1 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Identity/auth, Cases]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; IR; approval mapping |
| **D-012** Former-agent read access | P1 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/support]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; IR; approval mapping |
| **D-013** AI context/retention | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[AI orchestration, Cases]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: UNKNOWN (retention/erasure input; role undefined)` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; Ops participant; IR; approval mapping |
| **D-014** SSE scope/reconnect | P1 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/SSE, AI orchestration]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; IR; approval mapping |
| **D-015** Transactional outbox | P1 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/events, Shared persistence]` | `UNKNOWN; PROP: Prod: PM; Sec: not required; Ops: UNKNOWN (needed if outbox selected)` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Ops participant if outbox; IR; approval mapping |
| **D-016** Idempotency retention/replay | P0 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Shared persistence, All mutating modules]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; IR; approval mapping |
| **D-017** Optimistic concurrency | P1 | PROPOSED | `UNKNOWN; PROP: TA` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Shared contracts, Cases, Inventory]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; PM/SR participants; IR; approval mapping |
| **D-018** Case lifecycle/reopening | P0 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/support, Inventory/reservations/delivery]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |
| **D-019** Workload/supervisor role | P1 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Cases/support, Identity/auth]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; IR; approval mapping |
| **D-020** Documentation authority | P0 | APPROVED | `UNKNOWN; PROP: PM` | **Documented:** repository user 2026-12-30; PM amendment 2026-12-31. `PROP: PO` | `UNKNOWN; PROP: TA (authority-map consistency)` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; authority mapping to PO; TA/product reviewer; IR |
| **D-021** Database schema baseline | P0 | PROPOSED | `UNKNOWN; PROP: TA` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Shared persistence, All modules]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: UNKNOWN (migration/ops input; role undefined)` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; SR; Ops participant; IR; approval mapping |
| **D-022** Canonical vocabulary | P0 | PROPOSED | `UNKNOWN; PROP: TA` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[All module boundaries]` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; PM/SR participants; IR; approval mapping |
| **D-023** Product requirements authority | P1 | APPROVED | `UNKNOWN; PROP: PM` | **Documented:** repository user 2026-12-30. `PROP: PO` | `UNKNOWN; PROP: none required (product documentation)` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; authority mapping to PO; product-review record; IR |
| **D-024** Documentation ownership | P1 | PROPOSED | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: none technical; repository-admin confirmation required (documented; role/name UNKNOWN)` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; repository-admin participant; IR; approval mapping |
| **D-025** Deployment/operations docs | P2 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA (deployment architecture)` | `UNKNOWN; PROP: Prod: PM; Sec: SR; Ops: UNKNOWN (documented operations decision; role undefined)` | `UNKNOWN; PROP: IR` | Accountable owner; TA; SR; Ops participant; IR; approval mapping |
| **D-026** Match requirement | P1 | OPEN | `UNKNOWN; PROP: PM` | `UNKNOWN; PROP: PO` | `UNKNOWN; PROP: TA + DO[Matching/reservations, Cases]` | `UNKNOWN; PROP: Prod: PM; Sec/Ops: not required` | `UNKNOWN; PROP: IR` | Accountable owner; TA/DO; Prod reviewer; IR; approval mapping |

### B.3 Matrix observations

- **No decision currently has a documented per-decision accountable owner.**
- **All 26 decisions lack a decision-level Independent Reviewer assignment.**
- **Technical, security, and domain reviewer identities are UNKNOWN** throughout, even where canonical documents imply their input is needed.
- **D-020 and D-023 have documented approval evidence**, but the role mapping to the proposed Project Owner authority is unresolved.
- **D-024 and D-025 require participants not covered by the proposed six-role model**—repository-admin and operations authority—and must be assigned explicitly if those roles are needed.
- The proposed assignments in the matrix are role-level only; no people are assumed or named.

---

## C. Decision Register Improvements

### C.1 Proposed additional fields

This is a proposed schema change for future adoption. The register was not modified.

| Field | Required | Purpose | Proposed content |
|---|---|---|---|
| **Accountable owner** | Yes | One role/person/team responsible for preparing and maintaining the decision proposal | Role + name/team if assigned; `UNKNOWN` if not yet assigned |
| **Approval authority** | Yes | Identifies who may mark the decision `APPROVED` or `REJECTED`, including delegation reference | Usually `Project Owner`; or `Delegate: <role/person>, scope, date` |
| **Technical reviewer** | Conditional | Records required technical architecture and domain review | List of `TA`, `DO[...]`, review status, reviewer identity, findings/blockers |
| **Required reviewers** | Conditional | Captures required product, security, operations, and other specialist reviews separately from technical review | Role, required/not-required, status, identity, evidence |
| **Dependencies** | Yes | Makes decision ordering explicit and prevents inconsistent approvals | List of `Decision ID`, relationship (`blocks`, `depends-on`, `related`), current status |
| **Acceptance criteria** | Yes | Defines observable completion/verification conditions | Testable criteria, required tests/evidence, canonical documents that must be updated |
| **Decision rationale** | Yes | Records why the chosen option was selected over alternatives | Problem, options considered, chosen option, reason, rejected alternatives, trade-offs |
| **Approval evidence** | Yes when approved | Links approval to an auditable artifact | Issue/PR/comment/meeting record/approval log reference, approver identity/role, scope |
| **Approval date** | Yes when approved | Records decision timing and amendment ordering | ISO date `YYYY-MM-DD`; for amendments, separate date |
| **Affected implementation issues** | Yes | Connects architecture decisions to roadmap and GitHub work | Roadmap IDs such as I4/I7/I16 and GitHub issue numbers once created |
| **Impacted documents** | Existing; retain | Identifies canonical documents requiring updates | File paths and section names |
| **Alternatives and trade-offs** | Existing partially; formalize | Ensures alternatives are documented and compared | Separate alternatives, pros/cons, risks |
| **Open blockers / missing information** | Proposed | Makes `BLOCKED` status actionable | Blocker description, dependency ID, missing evidence, owner, next action |
| **Proposal author and date** | Proposed | Records who proposed and when | Role/person and date |
| **Status history / amendments** | Proposed | Preserves audit trail instead of overwriting history | Previous status, change date, reason, approver, link to amendment decision |

### C.2 Proposed entry template

```markdown
### D-xxx — Decision title

- **Priority:** P0 | P1 | P2
- **Status:** OPEN | PROPOSED | BLOCKED | APPROVED | REJECTED
- **Accountable owner:** <role/person/team or UNKNOWN>
- **Approval authority:** Project Owner | <recorded delegate and scope> | UNKNOWN
- **Proposed by / date:** <role/person> / YYYY-MM-DD
- **Finding / problem:** ...
- **Question:** ...
- **Recommendation:** ...
- **Alternatives and trade-offs:** ...
- **Decision rationale:** ... (mandatory for APPROVED/REJECTED)
- **Dependencies:** D-xxx (blocks/depends-on/related); implementation issues Ix/Iy
- **Required technical reviewers:** TA; DO[domain]; status ...
- **Required product/security/operations reviewers:** ...; status ...
- **Independent reviewer:** <role/person>; status ...
- **Impacted documents:** path §section; ...
- **Acceptance criteria:** observable criteria and required tests/evidence
- **Affected implementation issues:** Ix, Iy, GitHub #...
- **Approval evidence:** link/artifact, approval decision, date
- **Approval date:** YYYY-MM-DD (or —)
- **Amendments / supersedes / superseded by:** ...
- **Open blockers / missing information:** ...
```

### C.3 Proposed schema rules

- `APPROVED` and `REJECTED` entries require rationale, approval evidence, approval date, and approver/authority.
- `PROPOSED` entries require recommendation, alternatives/trade-offs, dependencies, impacted documents, and acceptance criteria.
- `BLOCKED` entries require a named blocker and dependency or missing-information field.
- A decision cannot reference an implementation issue as affected unless the issue is linked or explicitly marked as planned.
- Amendments must preserve the original approval record and add an amendment record rather than overwrite history.

---

## D. Status Consistency

### D.1 Current definitions

From `docs/architecture/decision-register.md` §“Status definitions”:

- **OPEN:** no decision has been made.
- **PROPOSED:** a recommended option is recorded but not approved.
- **APPROVED:** the project owner explicitly approved the decision.
- **BLOCKED:** cannot be decided until a dependency is resolved.
- **REJECTED:** the proposed option was rejected.

### D.2 Inconsistency findings

All **10 `OPEN` entries** currently contain an explicit `Recommendation` section, which conflicts with the stated distinction between `OPEN` and `PROPOSED`:

| Decision | Current status | Contains documented recommendation? | Recommended classification under current definitions |
|---|---|---|---|
| **D-001** Trip association | OPEN | Yes | PROPOSED |
| **D-005** Reservation expiration | OPEN | Yes | PROPOSED |
| **D-007** Meaning of delivery | OPEN | Yes | PROPOSED |
| **D-010** Authentication/refresh scheme | OPEN | Yes | PROPOSED |
| **D-014** SSE scope/reconnect | OPEN | Yes | PROPOSED |
| **D-015** Transactional outbox | OPEN | Yes | PROPOSED |
| **D-018** Case lifecycle/reopening | OPEN | Yes | PROPOSED |
| **D-019** Support workload/supervisor role | OPEN | Yes | PROPOSED |
| **D-025** Deployment/operations docs | OPEN | Yes | PROPOSED |
| **D-026** Match requirement for reservation | OPEN | Yes | PROPOSED |

### D.3 Verification of other statuses

- All **14 `PROPOSED` entries** contain a recommendation and lack approval evidence, which is consistent with the current definition.
- Both **`APPROVED` entries**—D-020 and D-023—have recorded approval evidence, although authority-role mapping and acceptance evidence remain incomplete.
- **No entry currently uses `BLOCKED` or `REJECTED`.** Decisions with inferred dependencies, such as D-021 and D-004, cannot formally be marked `BLOCKED` until dependency fields are added and approved.

### D.4 Recommendation without changing statuses

Under the existing definitions, the consistent classification is:

- **D-001, D-005, D-007, D-010, D-014, D-015, D-018, D-019, D-025, D-026:** should be classified as `PROPOSED` if the recommendation remains in the entry.
- **Alternative:** If the team wants `OPEN` to mean “unresolved, with a working recommendation,” redefine `OPEN` explicitly and add a separate status such as `UNTRIAGED` or `NO PROPOSAL` for entries without a recommendation.
- **Do not mix** definitions: an entry with a recorded recommendation should not remain `OPEN` under the current definition without a documented reason.

**No statuses were changed by this analysis.** Reclassification requires a governance-approved register change.

---

## E. Decision Approval Workflow

This is a proposed workflow. It retains the existing five status names and adds operational requirements.

### E.1 Proposed lifecycle

```text
OPEN ──> PROPOSED ──> APPROVED
  │          │
  │          ├──> REJECTED
  │          │
  │          └──> BLOCKED ──> PROPOSED
  │
  └──> BLOCKED ──> PROPOSED
```

### E.2 Status meanings and transition requirements

| Status | Entry criteria | Who acts | Exit criteria |
|---|---|---|---|
| **OPEN** | A question is identified and accepted into the register. Accountable owner and priority are assigned; no recommendation yet. | PM records; Project Manager or Project Owner triages priority and accountable owner. | Owner submits proposal → `PROPOSED`; decision is declined without proposal → `REJECTED`. |
| **PROPOSED** | Owner documents recommendation, alternatives, trade-offs, dependencies, impacted documents, acceptance criteria, reviewers, and affected implementation issues. Required reviews are assigned. | Accountable owner drafts; PM checks completeness; TA/DO/SR/Prod/Ops reviewers review; IR checks process and evidence. | Required reviews complete → approval request; unresolved dependency/evidence → `BLOCKED`; Project Owner rejects → `REJECTED`; Project Owner approves → `APPROVED`. |
| **BLOCKED** | Decision cannot proceed due to named dependency, unavailable evidence, unresolved conflict, or missing authority input. | Accountable owner or PM records blocker, dependency IDs, required input, and next review date. | Blocker resolved; return to `PROPOSED` with updated evidence. |
| **APPROVED** | Project Owner or documented delegate approves; required review outcomes and any risk acceptances recorded; rationale, approval evidence, approval date, and canonical docs updates recorded. | Project Owner approves; PM records evidence; Domain Owners/TA update canonical docs only through normal repository review. | Implementation proceeds subject to dependencies; amendments use a new amendment record. |
| **REJECTED** | Project Owner or documented delegate rejects a proposal; rationale, rejected option, date, and approver recorded; rejected alternative remains for history. | Project Owner decides; PM records. | New proposal may be submitted as a new decision or documented amendment/superseding decision. |

### E.3 Who can propose

Proposed:

- Project Owner;
- Project Manager;
- Technical Authority;
- Security Reviewer;
- Domain Owner;
- any developer or team member may submit a proposal to the PM or accountable owner for recording.

The Project Manager ensures the proposal is recorded in the register and has an accountable owner.

### E.4 Who reviews

Required review depends on decision type and impact:

- **Technical Authority:** all decisions affecting architecture, APIs, database schema, concurrency, persistence, or integration.
- **Domain Owner(s):** all decisions affecting their module boundary or shared contract.
- **Security Reviewer:** authentication, authorization, privacy, personal data, AI context, retention, replay, delivery access, and security-sensitive operations.
- **Project Manager:** product/business requirements and acceptance criteria for product-affecting decisions.
- **Operations participant:** deployment, worker, outbox, retention, backup, or runbook decisions; role/owner must be explicitly assigned or marked UNKNOWN.
- **Independent Reviewer:** every decision before approval; checks completeness, consistency, alternatives, evidence, and process compliance.

Reviewers must record their review outcome and any unresolved concern. Reviewer disagreement does not silently block; it must be recorded in the decision record and resolved or explicitly risk-accepted by the Project Owner.

### E.5 Who approves

**Proposed default:** Project Owner gives final `APPROVED` or `REJECTED` decision.

- Project Manager does **not** become final approver by implication.
- Project Owner may delegate specific approval authority only through a dated, scoped delegation recorded in the register.
- A delegate cannot approve outside the recorded scope.
- The accountable owner and Independent Reviewer for a decision cannot also serve as final approver unless the role is explicitly combined by a recorded governance decision.

### E.6 Required evidence for approval

An `APPROVED` decision must include:

1. **Decision rationale:** problem, chosen option, alternatives, trade-offs, and why rejected options were not chosen.
2. **Impacted documents:** canonical file paths and sections requiring updates.
3. **Dependencies:** explicit dependencies and their status.
4. **Acceptance criteria:** observable tests/checks and required evidence.
5. **Reviewer evidence:** technical, product, security, operations, and independent review records or documented waivers.
6. **Approval evidence:** approver identity/role, date, and artifact/link to the approval event.
7. **Affected implementation issues:** roadmap IDs/GitHub issue numbers.
8. **Risk acceptance:** explicit record of accepted residual risks or security exceptions.
9. **Implementation gate:** confirmation that no implementation work may rely on the decision before approval.

### E.7 Rejected decisions

A `REJECTED` decision must record:

- the rejected recommendation and alternatives;
- rationale for rejection;
- rejecting authority and date;
- whether the question is closed, deferred, or superseded;
- link to any replacement proposal or amendment;
- approval evidence location.

Rejected decisions remain in the register for traceability and must not be deleted or overwritten.

### E.8 Amendments to approved decisions

Proposed amendment process:

1. Do not overwrite the original decision, rationale, or approval record.
2. Create an amendment record or successor decision referencing the original ID: `Amends D-xxx`.
3. Record what changed, why, affected canonical documents, dependencies, acceptance criteria, and implementation impact.
4. Run required reviews for the changed scope.
5. Obtain Project Owner approval or documented delegate approval.
6. Record new approval evidence and date while preserving the original approval.
7. Update canonical documents only after the amendment is approved.
8. If an approved decision is materially reversed, create a superseding decision rather than silently rewriting history.

Examples of existing amendment precedent: `decision-register.md` D-020’s 2026-12-31 amendment preserves the original approval and records a separate PM-approved change.

---

## F. Recommended Next Decisions and PM Actions

### F.1 Recommended closure order after governance is established

This is a recommendation; no decisions were approved.

| Order | Decisions | Why first / dependencies | Required participants (proposed roles) |
|---:|---|---|---|
| **0** | Governance adoption: authority model, register schema, owner/reviewer assignments | Without explicit authority and owners, later approvals repeat the current ambiguity. | Project Owner, Project Manager, Technical Authority, Security Reviewer, Domain Owners or representatives, Independent Reviewer. No people assumed. |
| **1** | **D-022 + D-011** | D-022 defines vocabulary including normalized `email`; D-011 confirms the authentication identifier. They must align before API/DB naming freezes. D-011 is P1 but should be resolved alongside D-022 to avoid conflict. | D-022 accountable owner proposed TA; D-011 owner proposed PM; Product: PM; Technical: TA + DO[Identity/auth and consuming modules]; Security: SR; Independent: IR; Final: PO. |
| **2** | **D-001** | Trip association determines Case create schema, nullability, passenger-trip ownership, API validation, and roadmap I4/I7. It depends on D-022 vocabulary and product workflow input. | PM as accountable/product owner; TA; DO[Identity/trips, Cases]; no mandatory security/operations review identified; IR; final PO. |
| **3** | **D-002** | Case-to-item cardinality determines Case aggregate/API structure and affects matching, reservation cardinality, and D-003/D-004/D-026. It can proceed after or alongside D-001 once D-022 is settled. | PM as accountable/product owner; TA; DO[Cases, Inventory/reservations]; product review by PM; IR; final PO. |
| **4** | **D-018 + D-009** | D-018 defines lifecycle states, duplicate/reopen policy, and closure semantics; D-009 defines how current ownership is represented and enforced. They are co-dependent: owner pointer must be null outside `IN_PROGRESS` and equal the open assignment during `IN_PROGRESS`. D-009 also needs DB enforcement design and coordination with D-021. | D-018: PM accountable/product; TA; DO[Cases/support, Inventory/reservations/delivery]; IR; PO. D-009: TA accountable; PM and DO[Cases/support, Shared persistence]; SR for ownership authorization; IR; PO. |

**Why D-021 should not be approved first:** D-001, D-002, D-009, D-018, D-022, D-011, D-010, D-013, D-016, and P1 D-017 all affect schema fields, constraints, retention, or vocabulary. D-021 should be the final P0 schema gate after these decisions are resolved or explicitly scoped.

**Following this sequence:** after D-022/D-011, D-001, D-002, and D-018/D-009, proceed to D-003/D-004/D-026, then D-005/D-007/D-010/D-016/D-008, D-013, and finally D-021 reconciliation.

### F.2 Recommended PM actions

1. **Submit this governance proposal for review without changing the register or any decision status.**
2. **Clarify approval authority:** ask the Project Owner to confirm who may approve decisions, whether PM has delegated authority, and require any delegation to be recorded with scope and date.
3. **Assign owners and reviewers:** use Section B to assign role-level accountable owners and, where known, people/teams; leave `UNKNOWN` where assignments are not yet made. Ensure no role holder is assumed.
4. **Adopt the expanded register schema through a separate approved documentation change:** add accountable owner, approval authority, reviewers, dependencies, acceptance criteria, rationale, approval evidence/date, affected implementation issues, and blocker fields.
5. **Resolve status classification through governance:** decide whether to retain the current `OPEN`/`PROPOSED` definitions and reclassify the ten entries with recommendations, or redefine the status meanings; do not change statuses ad hoc.
6. **Repair documented inconsistencies through separate WP1 tasks:** 
   - reconcile D-020/D-023 approval-authority mapping;
   - complete `product-requirements.md` §8 open-decision references;
   - resolve D-017 version-field mismatch between API/domain/database;
   - specify missing database constraints and unique keys before D-021 approval;
   - record explicit dependencies and affected implementation issues for D-021/D-022.
7. **Schedule the first decision session for D-022 + D-011, followed by D-001 and D-002.** Prepare decision briefs containing alternatives, trade-offs, acceptance criteria, impacted docs, and required reviewer participation.
8. **Require the approval evidence packet** from Section E before marking any decision `APPROVED`; record rationale, reviewer outcomes, approval artifact, date, and affected issues.
9. **Block implementation reliance on unapproved recommendations:** keep the roadmap rule in `docs/development/implementation-roadmap.md` operative; only foundation work I1/I2 and non-schema scaffolding should proceed while P0 decisions remain unresolved.

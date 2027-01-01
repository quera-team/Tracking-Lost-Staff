# D-011 and D-022 Coordinated Review Record

**Date:** 2026-12-31  
**Status:** Preparatory advisory analysis only; not an architecture decision approval and not a substitute for required human role reviews  
**Scope:** D-011 (Authentication identifier) and D-022 (Canonical role, status, and field vocabulary)  
**Outcome:** Both decisions remain `PROPOSED`; no decision status or approval record was changed.

**Post-review harmonization note (2027-01-01):** D-011 and D-022 still remain `PROPOSED` with no approval evidence or date. Other decisions referenced in this advisory record (D-007, D-010, D-014, D-015, D-018, D-019, D-025, and D-026) were subsequently approved by explicit Project Owner directive on 2027-01-01; see [decision-register.md § Approval log](../architecture/decision-register.md#approval-log), which also records their unresolved `UNKNOWN` reviewer evidence. The cross-document bullet referencing D-026 as an open product decision describes this 2026-12-31 review snapshot, not current status.

## Required reviewer assignments

| Role | Required review | Current assignment | Review status |
|---|---|---|---|
| Project Owner | Final approval authority for each decision | Same person currently serving as Project Manager | Approval not recorded |
| Project Manager | Coordinates proposal, register maintenance, and cross-document consistency | Current Project Manager | Proposal prepared |
| Technical Authority | Identity/auth schema, normalization, API/database contracts, constraints, migration consistency | `UNKNOWN` | Not completed |
| Security Reviewer | Authentication identifier handling, enumeration, normalization collisions, rate limiting, credential/PII handling, role/event authorization vocabulary | `UNKNOWN` | Not completed |
| Domain Owner — identity/auth/trips | Primary domain for user identity and authentication identifier | `UNKNOWN` | Not completed |
| Domain Owner — cases/support and inventory/reservations/delivery | Consuming role, status, event, match, and reservation vocabulary | `UNKNOWN` | Not completed |
| Independent Reviewer | Decision-process completeness, evidence, alternatives, consistency, and required review coverage | `UNKNOWN` | Not completed |
| Independent human Pull Request reviewer | Independent review of the documentation PR under `.github/GITFLOW.md` | `UNKNOWN` (assigned per PR) | Not completed |

Unassigned reviewer roles are recorded as `UNKNOWN`. AI-assisted analysis below is advisory only and cannot complete any required reviewer role or Project Owner approval.

## Advisory technical analysis

- The existing domain, database, API, product, business-rule, security, and testing documents already use a largely consistent vocabulary. The main technical gaps were missing explicit PostgreSQL `CHECK` coverage for several vocabulary-backed columns, an undefined `CaseEventPublic` schema, and an unspecified deterministic email-normalization rule.
- The proposal keeps `email` as the sole authentication identifier and defines a single deterministic normalization pipeline in D-011. PostgreSQL uniqueness is enforced on the stored canonical `email` value; application pre-checks alone are not sufficient.
- D-022 is scoped to names and current baseline value sets. It does not decide D-005, D-009, D-018, D-019, D-021, or D-026 semantics; future changes require a dated amendment or successor decision.
- `database-design.md` now documents explicit `CHECK` constraints for the vocabulary-backed columns and delegates the identifier normalization rule to D-011 without duplicating it.
- `api-contracts.md` now defines `CaseEventPublic` with allow-listed fields and documents the D-011 login normalization and D-022 role/event vocabulary references.
- No application implementation, ORM model, or database migration was created by this review.

## Advisory security analysis

- Normalization collision and alias-input risks are addressed by requiring one shared normalization function, storing only canonical email, and enforcing PostgreSQL uniqueness.
- Account-enumeration risk is addressed by requiring the same generic authentication error for malformed, unknown, wrong-password, and disabled-account login attempts, together with rate limiting.
- Credential and personal-data risks are addressed by retaining password-hashing, token-validation, no-credential/token logging, active-user/current-role checks, and restricting email exposure to authorized DTOs and operational need.
- Role and owner vocabulary is security-sensitive: `PASSENGER` and `SUPPORT_AGENT` are authorization values, `assigned_agent_id` is an ownership pointer, and event/actor vocabularies affect audit attribution. Database constraints and API enum tests are required before implementation.
- No mandatory security or privacy requirement was waived, and no Project Owner risk acceptance was recorded.
- Formal Security Reviewer review is still required and remains `UNKNOWN`.

## Decision status and approval evidence

- **D-011:** Status remains `PROPOSED`. Approval evidence: none recorded. Approval date: none recorded. Required technical, security, domain, and independent reviews are not complete.
- **D-022:** Status remains `PROPOSED`. Approval evidence: none recorded. Approval date: none recorded. Required technical, security, domain, and independent reviews are not complete.
- The decisions must retain separate approval records. Approval of one does not approve the other.

## Cross-document reconciliation

- `docs/architecture/decision-register.md`: expanded D-011 and D-022 with structured proposal fields, dependencies, normalization spec, acceptance criteria, reviewer status, open blockers, and separate pending approval fields; split their approval-log rows while preserving D-020 and D-023 records.
- `docs/architecture/database-design.md`: marked vocabulary/identity baselines as pending decisions, referenced D-011 normalization, and added explicit `CHECK` coverage for vocabulary-backed columns.
- `docs/architecture/api-contracts.md`: referenced D-011/D-022, defined `CaseEventPublic`, and documented login normalization expectations.
- `docs/architecture/domain-model.md`: marked email/vocabulary baselines pending D-011/D-022 and clarified `AGENT` versus `SUPPORT_AGENT`.
- `docs/architecture/product-requirements.md`: referenced D-011 normalization, D-022 vocabulary, and added D-011, D-022, and D-026 to open product decisions.
- `docs/architecture/business-rules.md`: added identity/vocabulary baseline rules and scoped semantic decisions outside D-022.
- `docs/architecture/security-requirements.md`: mapped D-011 normalization/uniqueness, generic authentication errors, PII logging, and vocabulary test expectations.
- `docs/architecture/testing-strategy.md`: added normalization, uniqueness, vocabulary constraint, and acceptance-criteria tests.

## Remaining actions before approval

1. Complete Technical Authority, Security Reviewer, Domain Owner, and Independent Reviewer reviews and record findings, mitigations, and blockers in the decision records.
2. Resolve or record any security or technical blockers from those reviews.
3. Obtain explicit Project Owner approval separately for D-011 and D-022, with approval evidence and date for each.
4. Update each decision status and the approval log separately; preserve this review record as supporting evidence.
5. Submit the canonical-document changes through reviewed Pull Requests and obtain independent human PR approval.

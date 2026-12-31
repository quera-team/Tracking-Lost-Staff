> **Archived historical record (2026-12-30):** This consolidation plan and execution record is retained for traceability only and is non-normative. Active specifications live in [docs/architecture/](../../architecture/); the documentation authority map is [README.md §10](../../../README.md#10-documentation-authority).

# Documentation Consolidation Plan

**Project:** Lost & Found Tracking System
**Audit date:** 2026-12-30
**Branch:** `docs/architecture-consolidation`
**Status:** Approved by the repository user's explicit consolidation request and executed in Phase 6

## 1. Plan principles

- Keep one authoritative document per subject.
- Preserve historical information by moving legacy proposals and review evidence rather than deleting unique content.
- Delete only generated or fully duplicated artifacts after verifying their content exists elsewhere.
- Do not modify application code, database migrations, or application schemas.
- Do not mark unresolved product or architecture decisions as approved.
- Update all active references after moving or renaming files.

## 2. Disposition summary

| Disposition | Meaning |
|---|---|
| KEEP | Already authoritative or retained as evidence with only link/status updates. |
| UPDATE | Contains useful information but needed correction, consolidation, or link updates. |
| MERGE | Content incorporated into a canonical document before archiving or deleting the source. |
| ARCHIVE | Historical or superseded material retained for traceability under `docs/archive/`. |
| DELETE | Generated or fully duplicated artifact with no unique information. |
| CREATE | A necessary document that did not exist. |

### Disposition counts

| Disposition | Original artifacts |
|---|---:|
| KEEP | 2 |
| UPDATE | 25 |
| MERGE | 2 |
| ARCHIVE | 14 |
| DELETE | 1 |
| **Total inspected** | **44** |

The two merged sources are also accounted for by their final disposition: `senario.md` is archived, and `docs/prompts/Issue.md` is deleted after its content is preserved in the canonical task template.

## 3. Markdown documents inspected

| Original path | Disposition | Final path or destination | Reason |
|---|---|---|---|
| `README.md` | UPDATE | `README.md` | Kept as repository entry point; removed duplicated normative rules, fixed ADR authority, retained 4+1 headings and links. |
| `AGENTS.md` | UPDATE | `AGENTS.md` | Kept as agent entry point; added canonical-document links and removed conflicting status language. |
| `backend/AGENTS.md` | UPDATE | `backend/AGENTS.md` | Kept as backend instructions; linked canonical security and testing requirements. |
| `frontend/AGENTS.md` | UPDATE | `frontend/AGENTS.md` | Kept as frontend instructions; linked API, security, and stale-response requirements. |
| `docs/architecture/api-contracts.md` | UPDATE | `docs/architecture/api-contracts.md` | Rewritten as canonical API contract with canonical vocabulary, match endpoints, idempotency, stale-version behavior, and open decisions. |
| `docs/architecture/architecture-decisions.md` | UPDATE | `docs/architecture/architecture-decisions.md` | Reconciled ADR numbering and removed duplicated unresolved-question list. |
| `docs/architecture/business-rules.md` | UPDATE | `docs/architecture/business-rules.md` | Rewritten as canonical invariants using the 17-table vocabulary and explicit decision links. |
| `docs/architecture/database-design.md` | UPDATE | `docs/architecture/database-design.md` | Rewritten as the single 17-table PostgreSQL baseline with constraints, locks, and transaction boundaries. |
| `docs/architecture/database-designs-erds-domain-model-11.md` | KEEP | `docs/reviews/issue-11-database-architecture-review.md` | Retained as review evidence; not normative; moved out of active architecture path. |
| `docs/architecture/database_schema.md` | ARCHIVE | `docs/archive/architecture/database_schema.md` | Legacy 16-table schema with incompatible identifiers and entities; preserved for traceability. |
| `docs/architecture/decision-register.md` | UPDATE | `docs/architecture/decision-register.md` | Added documentation decisions, updated findings, recorded D-020 and D-023 approval, and added D-026. |
| `docs/architecture/domain-model.md` | UPDATE | `docs/architecture/domain-model.md` | Rewritten to match the canonical 17 entities, statuses, relationships, and privacy boundary. |
| `docs/architecture/security-requirements.md` | UPDATE | `docs/architecture/security-requirements.md` | Expanded into canonical security requirements with the 12 requested issue analyses and database/API/test protections. |
| `docs/architecture/senario.md` | MERGE | `docs/archive/architecture/senario.md` | Actor and workflow content consolidated into `product-requirements.md`; source archived as historical. |
| `docs/architecture/testing-strategy.md` | UPDATE | `docs/architecture/testing-strategy.md` | Aligned tests with canonical vocabulary and added restart, stale-client, privacy, and race evidence. |
| `docs/architecture/Data-base-final-fatemeh/README.md` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/README.md` | Phase 08 proposal overview; superseded by canonical database design. |
| `docs/architecture/Data-base-final-fatemeh/business-rules.md` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/business-rules.md` | Historical proposal rules; useful constraints extracted into canonical business rules and database design. |
| `docs/architecture/Data-base-final-fatemeh/data-dictionary.md` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/data-dictionary.md` | Competing dictionary with historical names; not maintained as a second authority. |
| `docs/architecture/Data-base-final-fatemeh/erd.md` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/erd.md` | Historical Mermaid ERD for the unapproved 16-table proposal. |
| `docs/development/INSTALL-FRAMEWORK.md` | ARCHIVE | `docs/archive/development/INSTALL-FRAMEWORK.md` | Historical patch-install instructions; files already exist and patch workflow is obsolete. |
| `docs/development/ai-agent-policy.md` | UPDATE | `docs/development/ai-agent-policy.md` | Linked canonical architecture authority and documentation governance. |
| `docs/development/codex-task-template.md` | UPDATE | `docs/development/codex-task-template.md` | Linked canonical documents and decision register; retained as the single task template. |
| `docs/development/coding-standards.md` | UPDATE | `docs/development/coding-standards.md` | Linked canonical security and testing requirements; aligned vocabulary and stale-response guidance. |
| `docs/development/multi-agent-workflow.md` | UPDATE | `docs/development/multi-agent-workflow.md` | Fixed `uv` commands for `backend/`, aligned issue-numbered branch naming, and linked Gitflow authority. |
| `docs/prompts/Architucture-review.md` | UPDATE | `docs/prompts/Architecture-review.md` | Fixed filename typo, replaced hard-coded issue placeholder, and linked canonical documents. |
| `docs/prompts/Issue.md` | MERGE | Deleted after merge into `docs/development/codex-task-template.md` | Fully duplicated the task-template purpose; no unique requirement remained. |
| `docs/prompts/code-review.md` | UPDATE | `docs/prompts/code-review.md` | Added canonical security, restart, stale-client, and privacy review checks. |
| `docs/reviews/backend-security-review.md` | UPDATE | `docs/reviews/backend-security-review.md` | Retained as review evidence; updated links to archived proposals and canonical documents. |
| `docs/reviews/issue-14-cross-architecture-review.md` | UPDATE | `docs/reviews/issue-14-cross-architecture-review.md` | Retained as review evidence; updated links to moved proposals and canonical documents. |
| `docs/architecture/documentation-inventory.md` | KEEP | `docs/architecture/documentation-inventory.md` | Phase 1 pre-consolidation inventory retained as audit evidence. |
| `implementation-roadmap.md` | UPDATE | `docs/development/implementation-roadmap.md` | Moved under development documentation and updated canonical links. |
| `github-issues/issue-15-revised-body.md` | ARCHIVE | `docs/archive/issues/issue-15-revised-body.md` | Issue planning history; not a canonical specification. |
| `.github/pull_request_template.md` | UPDATE | `.github/pull_request_template.md` | Added canonical document and decision-register checks. |
| `.github/ISSUE_TEMPLATE/bug_report.md` | UPDATE | `.github/ISSUE_TEMPLATE/bug_report.md` | Corrected Python version to 3.12 and aligned repository terminology. |

## 4. Non-Markdown technical artifacts inspected

| Original path | Disposition | Final path or destination | Reason |
|---|---|---|---|
| `0001-add-architecture-consolidation-docs.patch` | DELETE | Removed | Generated patch duplicated the current decision register and security requirements; no unique content. |
| `apply-framework.patch` | ARCHIVE | `docs/archive/development/apply-framework.patch` | Historical framework installation patch; preserved for traceability. |
| `docs/architecture/ERD.svg` | ARCHIVE | `docs/archive/architecture/ERD.svg` | Legacy ERD with bigint identifiers and no canonical assignment or match model. |
| `docs/architecture/Data-base-final-fatemeh/Phase_08_ERD_Full.png` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/Phase_08_ERD_Full.png` | Historical visual ERD for the unapproved 16-table proposal. |
| `docs/architecture/Data-base-final-fatemeh/ERD.dbml` | ARCHIVE | `docs/archive/architecture/Data-base-final-fatemeh/ERD.dbml` | Historical Phase 08 DBML proposal. |
| `docs/architecture/database-design-and-flow-saghi/ERD-v3.dbml` | ARCHIVE | `docs/archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml` | Historical V3 proposal; composite-FK and guard ideas extracted into canonical design. |
| `docs/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql` | ARCHIVE | `docs/archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql` | Historical guard SQL tied to the V3 schema; not executable against the canonical baseline. |
| `docs/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html` | ARCHIVE | `docs/archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html` | Historical flow-review evidence. |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | UPDATE | `.github/ISSUE_TEMPLATE/feature_request.yml` | Added canonical-document and decision-impact guidance. |
| `.github/workflows/ci.yml` | UPDATE | `.github/workflows/ci.yml` | Kept current Python checks; PostgreSQL and migration lanes remain follow-up work tied to testing strategy. |

## 5. Created documents

Created earlier in the audit:

| Path | Purpose |
|---|---|
| `docs/architecture/documentation-inventory.md` | Phase 1 inventory of the pre-consolidation documentation set. |
| `docs/architecture/security-requirements.md` | Canonical security requirements and the 12 requested security issue analyses. |

Created in Phase 6:

| Path | Purpose |
|---|---|
| `docs/architecture/product-requirements.md` | Single authoritative product-requirements document. |
| `docs/architecture/documentation-audit-report.md` | Documentation analysis, authority map, ownership matrix, and confirmed findings. |
| `docs/architecture/documentation-consolidation-plan.md` | This disposition plan and execution record. |
| `docs/architecture/documentation-change-log.md` | Traceable record of created, updated, moved, archived, and deleted files. |
| `docs/architecture/documentation-validation-report.md` | Final consistency validation and command evidence. |
| `docs/archive/README.md` | Archive policy and index of historical proposals. |

## 6. Execution order

1. Inventory and link check.
2. Decision register update.
3. Archive and move historical artifacts.
4. Rewrite canonical architecture documents.
5. Update development, prompt, template, and review links.
6. Remove generated and fully duplicated files.
7. Run link, obsolete-term, decision-status, and diff checks.
8. Record the change log and validation report.

## 7. Safety checks

- No application source code was modified.
- No database migration or application schema was modified.
- Historical proposals were archived before moving or deleting any source.
- No unresolved decision was marked `APPROVED`.
- No new product feature was introduced.
- Every active document links to a single authoritative source for shared rules.

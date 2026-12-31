> **Archived historical record (2026-12-30):** This branch-specific consolidation change log is retained for traceability only and is non-normative. Active specifications live in [docs/architecture/](../../architecture/); the documentation authority map is [README.md §10](../../../README.md#10-documentation-authority).

# Documentation Change Log

**Project:** Lost & Found Tracking System
**Change date:** 2026-12-30
**Branch:** `docs/architecture-consolidation`
**Scope:** Documentation consolidation only; no application code, migrations, or database schemas changed

## 1. Created

| Path | Purpose |
|---|---|
| `docs/architecture/documentation-inventory.md` | Phase 1 inventory of 34 Markdown documents and 10 non-Markdown artifacts. |
| `docs/architecture/documentation-audit-report.md` | Documentation analysis, authority map, ownership matrix, and confirmed findings. |
| `docs/architecture/documentation-consolidation-plan.md` | Disposition plan and execution record for all inspected artifacts. |
| `docs/architecture/product-requirements.md` | Single authoritative product-requirements document. |
| `docs/architecture/security-requirements.md` | Canonical security requirements and the 12 requested security issue analyses. |
| `docs/architecture/documentation-change-log.md` | This change log. |
| `docs/architecture/documentation-validation-report.md` | Final consistency validation and command evidence. |
| `docs/archive/README.md` | Archive policy and index of historical proposals. |

## 2. Updated

### Canonical architecture documents

- `README.md` — replaced duplicated normative content with a 4+1 entry point and canonical-document links; fixed ADR authority.
- `docs/architecture/product-requirements.md` — created as the single product-requirements authority.
- `docs/architecture/business-rules.md` — aligned invariants with the 17-table vocabulary and explicit decision links.
- `docs/architecture/domain-model.md` — aligned entities, relationships, lifecycles, and privacy boundary with the canonical database baseline.
- `docs/architecture/database-design.md` — replaced the competing schema with the 17-table PostgreSQL baseline, constraints, locks, and transaction boundaries.
- `docs/architecture/api-contracts.md` — aligned DTOs, statuses, endpoints, idempotency, stale-version behavior, and open decisions.
- `docs/architecture/architecture-decisions.md` — reconciled ADR numbering and removed the duplicate unresolved-question list.
- `docs/architecture/security-requirements.md` — expanded with detailed failure scenarios, root causes, database/API protections, and tests for all 12 requested security areas.
- `docs/architecture/testing-strategy.md` — aligned tests with canonical vocabulary and added restart, stale-client, privacy, and race evidence.
- `docs/architecture/decision-register.md` — added D-020 through D-026, updated findings, and recorded the two user-approved documentation decisions.
- `docs/architecture/documentation-inventory.md` — retained as the Phase 1 snapshot; no retroactive rewrite of pre-consolidation paths.
- `docs/architecture/documentation-audit-report.md` — updated authority links and final audit findings.
- `docs/architecture/documentation-consolidation-plan.md` — recorded dispositions and counts.
- `docs/architecture/documentation-change-log.md` — recorded this consolidation.
- `docs/architecture/documentation-validation-report.md` — recorded validation results.

### Development, governance, and templates

- `AGENTS.md` — linked canonical documents and removed conflicting architecture-status language.
- `backend/AGENTS.md` — linked canonical security and testing requirements.
- `frontend/AGENTS.md` — linked canonical API, security, and stale-response requirements.
- `.github/GITFLOW.md` — aligned branch examples with issue-numbered feature and bugfix branches.
- `.github/ISSUE_TEMPLATE/bug_report.md` — corrected Python version to 3.12 and repository terminology.
- `.github/ISSUE_TEMPLATE/feature_request.yml` — added canonical-document and decision-impact guidance.
- `.github/pull_request_template.md` — added canonical-document and decision-register checks.
- `docs/development/ai-agent-policy.md` — added canonical documentation authority and documentation-change guidance.
- `docs/development/coding-standards.md` — linked canonical security and testing requirements and added stale-client guidance.
- `docs/development/multi-agent-workflow.md` — fixed `uv` commands for `backend/` and aligned branch/worktree examples.
- `docs/development/codex-task-template.md` — linked canonical documents and decision register.
- `docs/development/implementation-roadmap.md` — moved from repository root and updated canonical paths and decision wording.
- `docs/prompts/Architecture-review.md` — renamed from `Architucture-review.md`, replaced hard-coded issue placeholder, and linked canonical documents.
- `docs/prompts/code-review.md` — added canonical security, restart, stale-client, and privacy review checks.

### Review evidence

- `docs/reviews/backend-security-review.md` — retained as evidence; updated links to archived proposals and canonical documents.
- `docs/reviews/issue-14-cross-architecture-review.md` — retained as evidence; updated links to moved proposals and canonical anchors.
- `docs/reviews/issue-11-database-architecture-review.md` — moved from `docs/architecture/` and marked as review evidence.

## 3. Moved

| From | To | Reason |
|---|---|---|
| `docs/architecture/database-designs-erds-domain-model-11.md` | `docs/reviews/issue-11-database-architecture-review.md` | Review evidence belongs under `docs/reviews/`. |
| `implementation-roadmap.md` | `docs/development/implementation-roadmap.md` | Planning material belongs under development documentation. |
| `docs/prompts/Architucture-review.md` | `docs/prompts/Architecture-review.md` | Corrected filename typo. |

## 4. Archived

| From | To | Reason |
|---|---|---|
| `docs/architecture/Data-base-final-fatemeh/` | `docs/archive/architecture/Data-base-final-fatemeh/` | Historical Phase 08 16-table proposal. |
| `docs/architecture/database-design-and-flow-saghi/` | `docs/archive/architecture/database-design-and-flow-saghi/` | Historical V3 proposal and guard SQL. |
| `docs/architecture/database_schema.md` | `docs/archive/architecture/database_schema.md` | Legacy 16-table schema. |
| `docs/architecture/ERD.svg` | `docs/archive/architecture/ERD.svg` | Legacy ERD. |
| `docs/architecture/senario.md` | `docs/archive/architecture/senario.md` | Workflow content consolidated into `product-requirements.md`. |
| `docs/development/INSTALL-FRAMEWORK.md` | `docs/archive/development/INSTALL-FRAMEWORK.md` | Historical framework installation instructions. |
| `apply-framework.patch` | `docs/archive/development/apply-framework.patch` | Historical framework patch. |
| `github-issues/issue-15-revised-body.md` | `docs/archive/issues/issue-15-revised-body.md` | Historical issue-planning body. |

## 5. Deleted

| Path | Reason |
|---|---|
| `0001-add-architecture-consolidation-docs.patch` | Generated patch duplicated current decision-register and security-requirements content; no unique information. |
| `docs/prompts/Issue.md` | Fully duplicated the task-template purpose; its unique content was preserved in `docs/development/codex-task-template.md`. |

## 6. Files intentionally not changed

- Application source code.
- Database migrations.
- Application database schemas.
- `backend/pyproject.toml`, `backend/uv.lock`, and dependency manifests.
- `.github/workflows/ci.yml` behavior; PostgreSQL and migration lanes remain follow-up work tied to `testing-strategy.md`.
- `.github/CODEOWNERS` ownership assignments; real usernames or team slugs are still required under D-024.

## 7. Traceability

All archived proposals remain available under `docs/archive/`. Review evidence remains under `docs/reviews/`. Unresolved choices are recorded in `docs/architecture/decision-register.md`; no unresolved decision was marked `APPROVED`.

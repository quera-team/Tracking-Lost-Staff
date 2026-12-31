> **Archived historical record (2026-12-30):** This Phase 1 inventory is retained for traceability only and is non-normative. Active specifications live in [docs/architecture/](../../architecture/); the documentation authority map is [README.md §10](../../../README.md#10-documentation-authority).

# Documentation Inventory

**Project:** Lost & Found Tracking System
**Audit date:** 2026-12-30
**Branch:** `docs/architecture-consolidation`
**Phase:** Phase 1 inventory (no canonical files changed)

## 1. Scope and counts

This inventory covers the repository documentation and technical specification set as it existed before Phase 6 consolidation.

| Category | Count |
|---|---:|
| Markdown documents | 34 |
| Non-Markdown technical specifications and artifacts | 10 |
| Total documentation/specification artifacts | 44 |
| Supporting repository/configuration files inspected | 8 |

Supporting files inspected separately: `.github/CODEOWNERS`, `.gitignore`, `backend/.python-version`, `backend/main.py`, `backend/pyproject.toml`, `backend/requirements.txt`, `backend/uv.lock`, and `LICENSE`.

## 2. Status vocabulary

| Status | Meaning |
|---|---|
| Active | Current working guidance or template. |
| Proposed | Useful design content, but not approved as the canonical contract. |
| Review | Evidence or assessment; not itself a normative specification. |
| Legacy | Superseded or structurally incompatible with the current direction. |
| Historical | Retained for traceability only. |
| Template | Reusable issue, PR, or prompt template. |
| Automation | CI or repository automation. |
| Planning | Roadmap or issue-planning material. |
| Generated | Reproducible or temporary artifact. |

## 3. Architecture and product documents

| File path | Purpose | Current status | Actively maintained | Overlaps with | Contradictions | Recommendation |
|---|---|---|---|---|---|---|
| `README.md` | 4+1 architecture overview, actors, workflows, scenarios, testing summary, ADR table | Draft | Yes | `docs/architecture/*`, `senario.md`, `architecture-decisions.md`, `business-rules.md`, `testing-strategy.md` | ADR numbering differs from `architecture-decisions.md`; mixes item and reservation lifecycle states; omits `CaseAssignment`; duplicates rules and tests; uses `assigned_agent` terminology | **UPDATE**: keep as project and 4+1 entry point; remove normative duplication and link canonical documents |
| `docs/architecture/senario.md` | Actor list and primary passenger-to-delivery workflow | Active, unlabelled | Yes | `README.md`, product requirements | Assumes trip selection before report creation; no status or authority marker | **UPDATE**: retain as workflow reference or merge into `product-requirements.md`; mark as non-normative if retained |
| `docs/architecture/domain-model.md` | Entities, keys, relationships, aggregates, lifecycle and privacy boundary | Proposed | Yes | `README.md`, `database-design.md`, `api-contracts.md`, `business-rules.md` | Role names differ from Phase 08/V3; `trip_id` nullable; case statuses differ from Phase 08/V3; reservation expiration conditional; no explicit `CaseItemMatch` entity | **UPDATE**: canonical domain model; reconcile vocabulary and decisions |
| `docs/architecture/business-rules.md` | Core invariants for ownership, reservations, retries, merging, cancellation, delivery and privacy | Proposed | Yes | `README.md`, `domain-model.md`, `database-design.md`, `api-contracts.md`, `security-requirements.md` | Mentions `EXPIRED` although expiration is open; delivery references “close/resolve” without one lifecycle; notes/driver privacy rules are summarized elsewhere | **UPDATE**: canonical business rules; remove unresolved alternatives from normative text and link decisions |
| `docs/architecture/api-contracts.md` | Proposed REST/SSE endpoints, schemas, errors, idempotency and authorization | Proposed | Yes | `domain-model.md`, `business-rules.md`, `database-design.md`, `security-requirements.md`, `testing-strategy.md` | Optional `trip_id`; optional `expires_at`; email login versus DBML username; status/role names vary; no version/ETag contract; missing explicit `CaseItemMatch` and several request fields | **UPDATE**: canonical API contract after decisions; align all schemas and statuses |
| `docs/architecture/database-design.md` | PostgreSQL schema, enums, indexes, locking and transaction boundaries | Proposed | Yes | `database_schema.md`, Phase 08, V3, Issue #11 review | Uses `SUPPORT_AGENT`, `OPEN`, `EXPIRED`, `WITHDRAWN`, `idempotency_records`; other proposals use `OPERATOR`, `AI_ACTIVE`, `COMPLETED`, `MERGED`, `operation_requests` | **UPDATE**: canonical database design; adopt one schema baseline after D-020/D-021 |
| `docs/architecture/architecture-decisions.md` | ADR-001 through ADR-010 and unresolved questions | Proposed | Yes | `README.md` ADR table, `decision-register.md` | ADR-005/006/007 meanings differ from README; unresolved questions overlap decision register | **UPDATE**: canonical ADR record; reconcile numbering and mark accepted/rejected/open decisions |
| `docs/architecture/decision-register.md` | Decision management with D-001 through D-019 | Draft | Yes | `architecture-decisions.md`, Issue #15 body, audit report | Does not yet include documentation-authority decisions; many decisions remain open/proposed | **KEEP/UPDATE**: canonical decision register; add documentation decisions after approval |
| `docs/architecture/security-requirements.md` | Authentication, authorization, privacy, concurrency, idempotency, recovery and stale-client requirements | Consolidation draft | Yes | `backend-security-review.md`, `api-contracts.md`, `business-rules.md`, `testing-strategy.md` | No direct contradiction found; it is not yet linked from all canonical documents | **KEEP/UPDATE**: canonical security requirements; link from API, business rules, testing and AGENTS |
| `docs/architecture/testing-strategy.md` | Unit, integration, concurrency, failure/retry and CI test requirements | Proposed | Yes | `README.md`, `business-rules.md`, `security-requirements.md`, CI | Mentions expiration worker and optional outbox before decisions; no explicit stale-client test for API versioning | **UPDATE**: canonical testing strategy; map every critical invariant to a test |
| `docs/architecture/database_schema.md` | Legacy 16-table schema with bigint IDs, username, drivers and sessions | Legacy | No | `database-design.md`, Phase 08, V3, `ERD.svg` | Bigint vs UUID; username vs email; `drivers`/private fields; no canonical assignment/matching model; incomplete column names | **ARCHIVE**: mark historical; do not use as active schema |
| `docs/architecture/database-designs-erds-domain-model-11.md` | Issue #11 database architecture review and recommended 17-table model | Review | No | `database-design.md`, Phase 08, V3 | Contains recommendations and unresolved decisions; not an approved schema | **ARCHIVE/MOVE**: retain under reviews as evidence; do not present as normative |
| `docs/architecture/Data-base-final-fatemeh/README.md` | Phase 08 proposal overview | Proposed/historical | No | `database-design.md`, V3, `database_schema.md` | 16-table model; username; `OPERATOR`; required trip; current/last operator ambiguity | **MERGE/ARCHIVE**: extract useful constraints, then archive proposal |
| `docs/architecture/Data-base-final-fatemeh/business-rules.md` | Phase 08 table controls and workflow interpretation | Proposed/historical | No | `business-rules.md`, `database-design.md` | Role `OPERATOR`; `AI_ACTIVE`; notes by both agents; reservation uniqueness includes `DELIVERED`; no auth token table | **MERGE/ARCHIVE**: preserve useful constraints in canonical design, then archive |
| `docs/architecture/Data-base-final-fatemeh/data-dictionary.md` | Phase 08 field-level dictionary | Proposed/historical | No | `database-design.md`, `domain-model.md` | Username, `current_operator_id` last-operator semantics, `operation_requests`, 16-table names | **ARCHIVE**: historical proposal; do not maintain two dictionaries |
| `docs/architecture/Data-base-final-fatemeh/erd.md` | Phase 08 Mermaid ERD | Proposed/historical | No | `ERD.dbml`, `ERD.svg`, `database-design.md` | 16-table proposal; `item_id` naming; no canonical match model | **ARCHIVE**: historical diagram |
| `docs/architecture/ERD.svg` | Original ERD diagram | Legacy | No | `database_schema.md`, `database-design.md` | Bigint, legacy entities, no partial uniqueness or assignment history | **ARCHIVE**: replace with generated canonical ERD after approval |
| `docs/architecture/Data-base-final-fatemeh/Phase_08_ERD_Full.png` | Phase 08 visual ERD | Historical | No | Phase 08 docs | Visual representation of unapproved 16-table proposal | **ARCHIVE**: historical evidence |
| `docs/architecture/Data-base-final-fatemeh/ERD.dbml` | Phase 08 editable DBML | Proposed/historical | No | `database-design.md`, V3 | 16-table model; username; `OPERATOR`; required trip; current/last operator ambiguity | **ARCHIVE**: preserve proposal; canonical DBML to be generated from approved design |
| `docs/architecture/database-design-and-flow-saghi/ERD-v3.dbml` | V3 18-table proposal | Proposed/historical | No | `database-design.md`, Phase 08 | `COMPLETED` reservation status; separate deliveries; `requests` and `case_item_matches`; role `OPERATOR`; required trip | **MERGE/ARCHIVE**: retain useful composite-FK and guard patterns; archive proposal |
| `docs/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql` | V3 supplemental indexes, triggers and consistency checks | Proposed/historical | No | `database-design.md`, `database-designs-erds-domain-model-11.md` | Assumes V3 tables/statuses; not executable against canonical schema | **MERGE/ARCHIVE**: extract useful guard patterns into canonical design; archive proposal SQL |
| `docs/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html` | V3 flow review with frames and retry scenarios | Review/historical | No | `database-designs-erds-domain-model-11.md`, `issue-14-cross-architecture-review.md` | Long-form proposal evidence; not a normative specification | **ARCHIVE**: retain as historical review evidence |

## 4. Development, process and governance documents

| File path | Purpose | Current status | Actively maintained | Overlaps with | Contradictions | Recommendation |
|---|---|---|---|---|---|---|
| `AGENTS.md` | Repository-level coding-agent and contribution instructions | Active | Yes | `README.md`, `backend/AGENTS.md`, `frontend/AGENTS.md`, `.github/GITFLOW.md`, `ai-agent-policy.md` | Summarizes rules that are defined elsewhere; says approved 4+1 architecture while README is draft; duplicate Git/commit rules | **KEEP/UPDATE**: keep as agent entry point; link canonical docs and remove duplicate definitions |
| `backend/AGENTS.md` | Backend-specific agent instructions | Active | Yes | `coding-standards.md`, `security-requirements.md`, `testing-strategy.md` | Some rules duplicate root instructions; no direct contradiction found | **KEEP/UPDATE**: link canonical architecture/security/testing documents |
| `frontend/AGENTS.md` | Frontend-specific agent instructions | Active | Yes | `coding-standards.md`, `api-contracts.md`, `security-requirements.md` | No direct contradiction found | **KEEP/UPDATE**: link canonical API and security documents |
| `.github/GITFLOW.md` | Gitflow branches, commit format, PR and release workflow | Active | Yes | `AGENTS.md`, `multi-agent-workflow.md`, `ai-agent-policy.md` | Branch examples omit issue numbers while `multi-agent-workflow.md` requires issue-numbered branches | **KEEP/UPDATE**: authoritative Git workflow; align branch naming with multi-agent workflow |
| `docs/development/ai-agent-policy.md` | Codex roles, ownership, safe use, review and escalation | Active | Yes | `AGENTS.md`, `multi-agent-workflow.md`, `codex-task-template.md` | No direct contradiction found; repeats some root rules | **KEEP/UPDATE**: authoritative AI-agent policy; cross-reference Gitflow and architecture authority map |
| `docs/development/coding-standards.md` | Python/FastAPI, database, API, frontend, AI and testing standards | Active | Yes | `AGENTS.md`, `backend/AGENTS.md`, `frontend/AGENTS.md`, `security-requirements.md` | Some security/testing requirements are repeated; no direct contradiction found | **KEEP/UPDATE**: authoritative coding standards; link canonical security and testing docs |
| `docs/development/codex-task-template.md` | Prompt template for issue implementation sessions | Template | Yes | `docs/prompts/Issue.md`, `ai-agent-policy.md` | Overlaps `docs/prompts/Issue.md`; no direct contradiction found | **KEEP/UPDATE**: retain as canonical task template and make `Issue.md` a short pointer or merge |
| `docs/development/multi-agent-workflow.md` | Team model, worktrees, branches, PRs and Project Manager dashboard | Active | Yes | `.github/GITFLOW.md`, `ai-agent-policy.md`, `AGENTS.md` | Branch naming differs from Gitflow examples; repeats commit/PR rules | **KEEP/UPDATE**: authoritative collaboration workflow; reference Gitflow for branch/commit authority |
| `docs/development/INSTALL-FRAMEWORK.md` | Historical instructions for applying the Codex framework patch | Historical | No | `README.md`, `docs/development/*` | Describes files as “added” even though they already exist; references a patch workflow no longer needed | **ARCHIVE**: historical setup record |
| `implementation-roadmap.md` | Solo execution roadmap and dependency sequence | Planning | Yes | Issue #15 body, decision register, architecture docs | Root placement makes it look like an active architecture document; references decisions still open | **UPDATE**: move under `docs/development/` and link canonical decision register |
| `github-issues/issue-15-revised-body.md` | Draft GitHub Issue #15 body | Planning | Yes | `decision-register.md`, `implementation-roadmap.md` | Issue body duplicates roadmap/acceptance criteria; not a canonical specification | **ARCHIVE**: keep as issue history or move under a clearly labelled issue archive |
| `.github/pull_request_template.md` | PR review checklist | Template | Yes | `AGENTS.md`, `ai-agent-policy.md`, `coding-standards.md` | No direct contradiction found | **KEEP/UPDATE**: link canonical security/testing requirements |
| `.github/ISSUE_TEMPLATE/bug_report.md` | Bug report template | Template | Yes | `feature_request.yml` | Environment example says Python 3.13 while `backend/.python-version` is 3.12 | **UPDATE**: align Python version and repository terminology |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | Structured feature issue template | Template | Yes | `codex-task-template.md`, `multi-agent-workflow.md` | No direct contradiction found | **KEEP/UPDATE**: add canonical document links and decision-impact field |

## 5. Review, prompt and technical artifacts

| File path | Purpose | Current status | Actively maintained | Overlaps with | Contradictions | Recommendation |
|---|---|---|---|---|---|---|
| `docs/reviews/backend-security-review.md` | Static backend security review with twelve risk areas | Review | Yes | `security-requirements.md`, `api-contracts.md`, `testing-strategy.md` | No direct contradiction; it is evidence, not a normative contract | **KEEP**: retain as review evidence; canonical requirements live in `security-requirements.md` |
| `docs/reviews/issue-14-cross-architecture-review.md` | Cross-architecture review of four proposals | Review | Yes | `database-designs-erds-domain-model-11.md`, `decision-register.md` | Documents contradictions that remain open; not itself a decision | **KEEP**: retain as historical review evidence |
| `docs/prompts/Architucture-review.md` | Architecture review prompt | Template | Yes | `docs/prompts/code-review.md` | Filename contains `Architucture`; prompt references Issue #42 placeholder | **UPDATE**: rename to `Architecture-review.md` in Phase 6 and link canonical docs |
| `docs/prompts/Issue.md` | Generic issue implementation prompt | Template | Yes | `codex-task-template.md` | Overlaps task template; Issue #42 placeholder | **MERGE/UPDATE**: make it a short pointer to `codex-task-template.md` or align both |
| `docs/prompts/code-review.md` | Independent code review prompt | Template | Yes | `backend-security-review.md`, `testing-strategy.md` | No direct contradiction found | **KEEP/UPDATE**: add canonical security/test references |
| `.github/workflows/ci.yml` | Python lint, format and conditional pytest workflow | Automation | Yes | `testing-strategy.md`, `multi-agent-workflow.md` | No PostgreSQL service or migration lane; pytest runs only when tests exist | **UPDATE**: align with approved test gates and add PostgreSQL/migration lanes when implementation exists |
| `0001-add-architecture-consolidation-docs.patch` | Generated patch containing decision register and security requirements | Generated | No | `decision-register.md`, `security-requirements.md` | Duplicates current working-tree content; stale generated artifact | **DELETE/ARCHIVE**: remove after confirming no unique content remains |
| `apply-framework.patch` | Historical patch that added the Codex framework | Historical | No | `AGENTS.md`, `docs/development/*`, `.github/*` | Framework files already exist; patch is no longer an active installation mechanism | **ARCHIVE**: historical artifact |

## 6. Supporting repository files

These files were inspected for consistency but are not counted as documentation artifacts.

| File | Inspection result |
|---|---|
| `.github/CODEOWNERS` | Commented examples only; no active ownership rules. Needs real owners. |
| `.gitignore` | Standard Python/tooling ignores; no documentation-specific issue found. |
| `backend/.python-version` | Python 3.12; bug template says 3.13. |
| `backend/main.py` | Placeholder greeting only; no runtime security surface. |
| `backend/pyproject.toml` | Python >=3.12; no Alembic or JWT dependency yet. |
| `backend/requirements.txt` | Mirrors runtime dependencies but is not the primary `uv` manifest; keep synchronized per AGENTS. |
| `backend/uv.lock` | Committed lockfile; no documentation issue found. |
| `LICENSE` | Project license; no documentation issue found. |

## 7. Inventory observations

- No broken relative Markdown links were found in the inspected Markdown files.
- External GitHub links were not validated because the audit was offline.
- The repository currently has no dedicated product-requirements document, deployment guide, or active database migration guide.
- The architecture folder contains normative proposals, review evidence, legacy diagrams, and competing schema proposals side by side; the authority marker is missing.
- `docs/architecture/decision-register.md` and `docs/architecture/security-requirements.md` are current working-tree additions on the documentation branch and are not yet approved.

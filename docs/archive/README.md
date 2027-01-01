# Documentation Archive

This directory contains historical proposals, legacy schemas, and superseded setup material. Archive content is retained for traceability only.

**Do not use archived files as implementation specifications.** Active requirements live in:

- [Product requirements](../architecture/product-requirements.md)
- [Business rules](../architecture/business-rules.md)
- [Domain model](../architecture/domain-model.md)
- [Database design](../architecture/database-design.md)
- [API contracts](../architecture/api-contracts.md)
- [Architecture decisions](../architecture/architecture-decisions.md)
- [Security requirements](../architecture/security-requirements.md)
- [Testing strategy](../architecture/testing-strategy.md)
- [Decision register](../architecture/decision-register.md)

## Archived consolidation records

Historical consolidation records from 2026-12-30 and the final Stage A validation report are preserved under `consolidation-2026-12-30/` for traceability only. Archived reports are historical evidence, not current normative policy unless separately approved; the authoritative documentation map is [README.md §10](../../README.md#10-documentation-authority).

- [documentation-inventory.md](consolidation-2026-12-30/documentation-inventory.md) — Phase 1 pre-consolidation inventory snapshot.
- [documentation-audit-report.md](consolidation-2026-12-30/documentation-audit-report.md) — historical audit evidence; formerly held a duplicate authority map.
- [documentation-consolidation-plan.md](consolidation-2026-12-30/documentation-consolidation-plan.md) — historical disposition plan and execution record.
- [documentation-change-log.md](consolidation-2026-12-30/documentation-change-log.md) — historical branch-specific change log.
- [documentation-validation-report.md](consolidation-2026-12-30/documentation-validation-report.md) — historical point-in-time validation snapshot (not a current gate).
- [stage-a-final-validation-report.md](consolidation-2026-12-30/stage-a-final-validation-report.md) — final Stage A governance and documentation validation report (historical evidence; non-normative).

## Archived architecture proposals

- `architecture/Data-base-final-fatemeh/` — Phase 08 16-table proposal, dictionary, ERD, and rules.
- `architecture/database-design-and-flow-saghi/` — V3 18-table proposal, guard SQL, and flow review.
- `architecture/database_schema.md` — legacy 16-table schema.
- `architecture/ERD.svg` — original ERD.
- `architecture/senario.md` — original actor and workflow scenario, consolidated into `product-requirements.md`.

## Archived governance proposals

- `governance/wp1-decision-governance-proposal.md` — historical WP1 governance proposal moved from the repository root before merge (traceability only; non-normative). Its PO/PM identity framing and §F.9 gate are superseded by [README.md §10](../README.md#10-documentation-authority), [decision-register.md](../architecture/decision-register.md), and [implementation-roadmap.md](../development/implementation-roadmap.md).

## Archived development and issue history

- `development/INSTALL-FRAMEWORK.md` — historical framework installation instructions.
- `development/apply-framework.patch` — historical framework patch.
- `issues/issue-15-revised-body.md` — historical Issue #15 planning body.

## Review evidence

Review evidence is kept under [docs/reviews/](../reviews/) rather than this archive:

- [Issue #11 database architecture review](../reviews/issue-11-database-architecture-review.md)
- [Issue #14 cross-architecture review](../reviews/issue-14-cross-architecture-review.md)
- [Backend security review](../reviews/backend-security-review.md)

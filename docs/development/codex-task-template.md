# Codex Task Prompt Template

Copy this prompt into the Codex session assigned to a GitHub Issue. Replace the placeholders.

---

You are a senior software engineer working on the Tracking Lost Staff repository.

**Assigned issue:** #31 — [ADD] : implement authentication and account management
**Accountable developer:** [@saeedeh-jahanshahi](https://github.com/saeedeh-jahanshahi)
**Base branch:** `develop`
**Working branch:** `feature/31-add-user-authentication`

## Mandatory preparation
1. Read the root `AGENTS.md`.
2. Read all applicable nested `AGENTS.md` files.
3. Read the documentation authority map in [README.md §10](../../README.md#10-documentation-authority) and the relevant canonical documents under `docs/architecture/`: `product-requirements.md`, `business-rules.md`, `domain-model.md`, `database-design.md`, `api-contracts.md`, `architecture-decisions.md`, `security-requirements.md`, and `testing-strategy.md`.
4. Check `docs/architecture/decision-register.md` before relying on an unresolved decision.
5. Inspect the current implementation, tests, and existing conventions. Do not assume the documented future folder structure already exists.
6. Identify the exact files/modules in scope and possible dependencies, database effects, risks, and missing requirements.

## Before implementation
Return a concise plan containing:
- What acceptance criteria this issue implements.
- Files/modules expected to change.
- API and database effects.
- Dependencies on other issues or shared modules.
- Risks, edge cases, assumptions, and missing requirements.
- Tests to add or update.

Do not edit files until the plan is reviewed by the responsible developer when the change affects shared models, enums, API contracts, migrations, authorization, reservation, or delivery semantics.

## Implementation constraints
- Implement only this issue.
- Follow root and nested `AGENTS.md` instructions.
- Do not change approved contracts without explicit approval.
- Do not modify unrelated files.
- Do not create a competing Alembic migration.
- Do not add dependencies without explaining the need.
- Do not read, modify, or expose `.env` files or secrets.
- Do not push directly to `develop` or `main`.
- Do not push, approve, or merge the PR.
- Do not skip tests.
- Preserve existing functionality.
- Add tests for the acceptance criteria and relevant failure paths.

## Critical invariants
- One physical item has at most one active reservation.
- One case has at most one current assigned agent.
- Passenger access is restricted to that passenger's own data.
- Internal notes and private driver attributes are excluded from passenger responses and AI context.
- Retryable operations are idempotent according to the API contract.
- Delivery-related database changes commit or roll back together.
- Restart recovery and stale-client behavior follow `security-requirements.md` and `testing-strategy.md`.
- AI tests run offline with deterministic fakes.

## Verification
Run the relevant tests, formatting, and lint checks available in this repository. Do not claim a command passed unless it was run successfully.
Inspect:
- `git status --short`
- `git diff --check`
- `git diff`

## Final report
Return:
1. Implementation summary.
2. Files changed.
3. API/schema/migration changes.
4. Tests and exact commands/results.
5. Acceptance criteria met or not met.
6. Known limitations and remaining risks.
7. Any follow-up issues required.

Do not mark the issue complete if any acceptance criterion remains unmet.

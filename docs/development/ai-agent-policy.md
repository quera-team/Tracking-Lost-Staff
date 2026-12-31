# AI Coding-Agent Policy

**Project:** Tracking Lost Staff
**Primary coding agent:** OpenAI Codex
**Version control:** Git and GitHub CLI
**Applies to:** All five developers, the Project Manager, and any coding-agent sessions

## 1. Purpose

This policy defines how developers use Codex and subagents without losing architectural consistency, code ownership, reviewability, or repository safety.

AI agents assist with implementation. Human developers remain accountable for the code they submit.

## 1.1 Canonical documentation authority

Read the relevant documents under `docs/architecture/` before implementation. Each subject has one authoritative document; the documentation authority map is [README.md §10](../../README.md#10-documentation-authority). Check `docs/architecture/decision-register.md` before relying on an unresolved product or architecture choice. Do not create a second specification for the same subject.

## 2. Roles

| Role | Responsibility |
|---|---|
| Project Manager | Prioritizes work, approves requirements and acceptance criteria, coordinates shared architecture and API/database contracts, resolves cross-module conflicts, and coordinates integration and release readiness. |
| Developer (five developers) | Works on individually assigned issues, directs Codex, inspects changes, runs tests, and prepares the PR. Each issue has one accountable developer. |
| Primary Codex Agent | Implements one assigned issue within a defined scope |
| Codex Subagent | Performs bounded analysis, test design, or review tasks |

A subagent is not an additional human reviewer and cannot approve or merge a PR.

## 3. One issue, one owner, one write scope

- Every implementation session must reference a GitHub Issue.
- Every issue has one accountable developer.
- Each primary Codex session works on one issue at a time.
- Each issue uses a dedicated feature branch and preferably an isolated Git worktree.
- Define expected files/modules in the issue before coding.
- Two write-enabled agents must not edit the same file at the same time.
- Parallel subagents may investigate independently; parallel implementation is allowed only for non-overlapping file scopes with an explicit integration plan.
- If an agent discovers that another module or shared contract must change, it must stop and request coordination rather than silently expanding scope.

## 4. Shared-resource ownership

The following resources require explicit coordination:

- SQLAlchemy models shared across modules.
- Shared enums and Pydantic schemas.
- API contracts and OpenAPI behavior.
- Alembic migration history.
- Authentication dependencies and user context.
- Common frontend API clients and shared TypeScript types.
- CI, dependency manifests, and lockfiles.

The Project Manager appoints a temporary owner/steward when a shared change is needed. Do not create competing Alembic revisions in parallel.

## 5. Required agent workflow

1. Read root `AGENTS.md` and applicable nested instructions.
2. Read the relevant canonical documents under `docs/architecture/` and check unresolved decisions.
3. Inspect the current code and tests.
4. Restate the issue, acceptance criteria, assumptions, and affected files.
5. Propose a short implementation plan before editing.
6. Implement only the approved scope.
7. Add or update tests.
8. Run relevant checks and capture actual output.
9. Inspect `git diff` and remove unrelated changes.
10. Report changed files, commands/results, migration/API effects, limitations, and risks.
11. Let the human developer prepare and submit the PR.

Documentation-only work follows the same scope discipline. Archive historical material instead of deleting unique information, and update links when a document moves.

## 6. Safe use of subagents

Good parallel subagent tasks:
- Read-only repository investigation.
- Reviewing a design proposal.
- Enumerating edge cases and test cases.
- Reviewing a completed diff without editing it.
- Implementing tests in a separate, non-overlapping file scope when coordinated.

Avoid:
- Multiple agents concurrently changing the same service or model.
- Multiple agents creating migrations at the same time.
- Multiple agents changing the same API contract.
- Asking several agents to implement the same feature and then blindly combining outputs.

## 7. Data, secrets, and command safety

Agents must not:
- Read, print, copy, or commit real `.env` secrets.
- Include API keys, tokens, passwords, or real passenger/driver data in prompts, logs, tests, or commits.
- Run destructive database commands against shared or production environments.
- Force-push shared branches.
- Change branch protection, repository permissions, or GitHub settings.
- Merge or approve their own PR.
- Claim a test, build, or command passed unless it was actually executed and its result inspected.

Use synthetic test data and a disposable local/test database.

## 8. Required human review

The assigned developer must inspect the full diff and test results. A human reviewer other than the assigned developer must review the PR; the assigned developer must not approve or merge their own PR. The Project Manager resolves cross-module contract or scope disputes.

AI-generated review comments are advisory. A human reviewer owns the final review decision.

## 9. Definition of Done

A task is done only when:
- Acceptance criteria are met.
- Tests cover normal, error, and relevant concurrency/retry paths.
- Relevant lint/type/build/test checks pass.
- API/schema/migration documentation is updated.
- No secret or unrelated file is included.
- A human reviewer approves the PR.
- The PR is merged into `develop` and the integrated behavior is verified.

## 10. Escalation

Stop and ask the Project Manager when:
- Requirements conflict or are ambiguous.
- A shared API or database contract must change.
- A migration conflicts with another branch.
- An invariant cannot be guaranteed by the current design.
- Tests require external services or real credentials.
- The task scope is materially larger than its issue.

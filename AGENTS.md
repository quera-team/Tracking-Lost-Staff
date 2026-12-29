# Repository Instructions

## Project
Lost & Found Tracking System.

## Architecture
- Follow the approved 4+1 architecture.
- Use Modular Monolithic Architecture.
- Keep business modules separated.
- Read `docs/architecture/` before implementation.
- Read `docs/development/ai-agent-policy.md` before using Codex on a task.
- Read `docs/development/coding-standards.md` before changing application code.
- Treat approved API contracts and architecture decisions as shared interfaces.

## Technology Stack
- Frontend: React, TypeScript, Tailwind CSS.
- Backend: FastAPI, Pydantic.
- ORM: SQLAlchemy Async.
- Database: PostgreSQL.
- Migrations: Alembic.
- Tests: Pytest.
- Python version: follow `.python-version` and `pyproject.toml`.
- Dependency management: use `uv` and the committed `uv.lock`.

## Development Rules
1. Do not change approved API contracts without review.
2. Do not modify unrelated modules.
3. Keep business logic in service layers.
4. Keep database operations in repositories or the module's approved persistence boundary.
5. Use async database operations where the application uses async SQLAlchemy.
6. Validate authentication and authorization on the backend.
7. Never store plaintext passwords.
8. Never expose private driver information to passengers.
9. Never expose internal notes to the AI assistant.
10. Never commit secrets or `.env` files.
11. Do not add a second dependency lockfile or package manager without approval.
12. Update relevant architecture/API documentation when a shared contract changes.

## Critical Business Rules
- One physical item has at most one active reservation.
- One case has at most one current assigned agent.
- Repeated requests must be idempotent where the API contract requires it.
- Delivery must be transactional.
- Duplicate driver reports may reference one physical item.
- AI failures must not delete passenger messages.

## Codex and Parallel Work
- Work only on the GitHub Issue and feature branch assigned to you.
- Use an isolated Git worktree or clone for each independent Codex writing session.
- Do not let two agents edit the same file concurrently.
- Coordinate shared models, enums, API schemas, and Alembic migrations before changing them.
- Do not create competing Alembic revisions in parallel.
- Do not push directly to `main` or `develop`.
- Do not approve or merge your own Pull Request.
- Follow `docs/development/ai-agent-policy.md`.

## Testing
- Write tests for every business feature.
- Include concurrency tests for case assignment and reservations.
- Include failure and retry tests for critical operations.
- AI tests must work offline using mocks.
- Run relevant tests before submitting a PR.
- Use PostgreSQL integration tests for PostgreSQL-specific constraints and locking behavior.

## Git Rules
- Follow `.github/GITFLOW.md`.
- Use the existing commit format: `[TYPE] : description`.
- Allowed types: `[ADD]`, `[MOD]`, `[REM]`, `[UPD]`, `[REFF]`.
- Work on the assigned feature/bugfix branch.
- Do not push directly to `main` or `develop`.
- Do not merge your own PR.
- Do not force-push shared branches.

## Completion Requirements
Before declaring a task complete:
1. Implementation is finished.
2. Tests are written.
3. Relevant tests pass, and actual commands/results are reported.
4. Documentation is updated where needed.
5. The final diff contains only task-related changes.
6. Known limitations and remaining risks are reported.

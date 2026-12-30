# Backend Instructions

These instructions supplement the repository-root `AGENTS.md`. The root instructions always apply.

## Before editing
- Inspect the actual backend layout before assuming a module or file path.
- Read the canonical documents in `docs/architecture/`: `product-requirements.md`, `business-rules.md`, `domain-model.md`, `database-design.md`, `api-contracts.md`, `security-requirements.md`, and `testing-strategy.md`.
- Check `docs/architecture/decision-register.md` before relying on an unresolved product or architecture choice.
- The current repository may still be establishing its backend package structure. Do not move or rename existing files unless the assigned issue explicitly requires it.

## Python and dependencies
- Follow `.python-version` and `pyproject.toml`.
- Use `uv` with the committed `uv.lock`.
- Do not edit `requirements.txt`, `pyproject.toml`, or `uv.lock` independently; explain dependency changes in the PR and keep lockfiles synchronized.
- Use Python type hints and Pydantic request/response schemas.
- Prefer SQLAlchemy 2.x typed mappings and explicit async database APIs.

## Backend boundaries
- Routers handle HTTP concerns and delegate business operations.
- Services enforce business rules and authorize domain operations.
- Repositories/persistence adapters encapsulate database queries.
- Keep AI-provider calls behind an injectable provider interface.
- Do not make external AI calls from database models or repositories.
- Do not put business logic in Pydantic validators or route handlers.

## Transactions and concurrency
- Make transaction ownership explicit. A service operation that must be atomic should own or clearly receive the transaction boundary.
- Never rely on a pre-check in Python as the only protection against concurrent reservation or assignment.
- Use database constraints and appropriate conditional updates/row locking for contested operations.
- Do not generate or edit Alembic migrations concurrently with another developer. Coordinate a single migration owner for shared schema changes.
- Use PostgreSQL integration tests for partial unique indexes, locks, isolation, and race conditions.
- Idempotency state must survive process restarts; do not rely only on in-memory dictionaries.

## Security and privacy
- Derive the actor identity from the authenticated request context, never from an untrusted request body.
- Enforce object-level authorization on every case, message, trip, item, note, and reservation operation.
- Keep internal notes and private driver attributes out of passenger schemas and AI prompts.
- Never log passwords, tokens, API keys, or sensitive passenger/driver details.
- Follow `docs/architecture/security-requirements.md` for JWT validation, current-owner checks, idempotency, atomic delivery, restart recovery, and stale-client handling.

## Testing
- Follow `docs/architecture/testing-strategy.md`.
- Use deterministic AI fakes in tests. Tests must not require Internet access or a real API key.
- Test both API outcomes and persisted database state.
- Include rollback, retry-after-commit, restart, stale-version, and simultaneous-request scenarios for critical operations.
- Run:
  - `uv run ruff check .`
  - `uv run ruff format --check .`
  - `uv run pytest -q` (when tests are present)

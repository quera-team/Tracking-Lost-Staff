# Coding Standards

These are project-wide defaults. Existing code conventions and approved architecture documents take precedence where they are more specific.

## 1. General
- Prefer clear, explicit code over clever abstractions.
- Keep changes small and focused on one issue.
- Use descriptive names and meaningful error messages.
- Avoid duplicate business rules across frontend and backend; the backend is authoritative.
- Do not add dependencies without a concrete reason and PR explanation.

## 2. Python / FastAPI
- Follow the Python version in `.python-version` and `pyproject.toml`.
- Use type hints for public functions and service interfaces.
- Use Pydantic models for API input/output contracts.
- Use SQLAlchemy 2.x typed mappings and async sessions where appropriate.
- Keep route handlers thin; delegate business operations to services.
- Keep persistence queries in repositories/adapters or the module's documented persistence layer.
- Avoid broad `except Exception` unless it is a boundary that logs safely and maps to a known error.
- Do not swallow cancellation exceptions in async streaming code.
- Use Ruff for linting and formatting.

## 3. Database
- PostgreSQL is the source of truth for relational invariants.
- Use foreign keys, unique constraints, check constraints, and indexes where they enforce real domain rules.
- Define transaction boundaries explicitly.
- Use migrations for schema changes; do not modify an existing applied migration.
- Coordinate shared Alembic revisions through one migration owner.
- Concurrency behavior must be tested against PostgreSQL, not inferred from SQLite or mocked repositories.
- Store timestamps consistently (UTC recommended) and convert only at presentation boundaries.

## 4. API
- Follow `docs/architecture/api-contracts.md`.
- Follow `docs/architecture/security-requirements.md` for authentication, object-level authorization, privacy, idempotency, and stale-client handling.
- Keep request and response schemas explicit.
- Use consistent error response shapes and appropriate HTTP status codes.
- Authenticate and authorize every protected operation on the server.
- Enforce object ownership, not only user role.
- Document intentional contract changes and update relevant tests.
- Do not leak internal notes, private driver fields, or other passengers' data.

## 5. Frontend / TypeScript
- Use strict TypeScript types; avoid `any` unless justified and isolated.
- Keep API calls in the shared API/service layer.
- Handle loading, empty, error, and success states.
- Do not treat frontend state as proof of authorization or reservation availability.
- Ignore or reconcile stale responses so old data cannot overwrite newer server state.
- Render Markdown safely; raw HTML must remain disabled.
- Keep secrets out of browser code and frontend build variables.

## 6. AI integration
- Keep the provider behind an injectable interface.
- Use deterministic fake providers in tests.
- Do not send internal notes or private driver data to the model.
- Preserve the passenger's submitted message if model generation fails.
- Distinguish streaming, completed, failed, and cancelled assistant responses.
- Record latency/request/token metrics without logging prompt secrets or private information.

## 7. Testing
- Follow `docs/architecture/testing-strategy.md`.
- Test business behavior and persisted state, not only implementation details.
- Unit-test pure domain/service logic.
- Integration-test API and database behavior.
- Use real PostgreSQL connections for race/constraint tests.
- Test retries both before and after commit.
- Test restart recovery, stale versions, and out-of-order client responses where relevant.
- Keep AI tests offline and credential-free.
- Use synthetic users, trips, reports, and messages.

## 8. Git and commits
- Follow `.github/GITFLOW.md`.
- Commit format: `[TYPE] : description`.
- Allowed types: `[ADD]`, `[MOD]`, `[REM]`, `[UPD]`, `[REFF]`.
- Use one logical change per commit.
- Write commit descriptions in English and in the imperative mood.

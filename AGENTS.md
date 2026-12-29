# Repository Instructions

## Project
Lost & Found Tracking System.

## Architecture
- Follow the approved 4+1 architecture.
- Use Modular Monolithic Architecture.
- Keep business modules separated.
- Read docs/architecture before implementation.

## Technology Stack
- Frontend: React, TypeScript, Tailwind CSS.
- Backend: FastAPI, Pydantic.
- ORM: SQLAlchemy Async.
- Database: PostgreSQL.
- Migrations: Alembic.
- Tests: Pytest.

## Development Rules

1. Do not change approved API contracts without review.
2. Do not modify unrelated modules.
3. Keep business logic in service layers.
4. Keep database operations in repositories.
5. Use async database operations.
6. Validate authentication and authorization on the backend.
7. Never store plaintext passwords.
8. Never expose private driver information to passengers.
9. Never expose internal notes to the AI assistant.
10. Never commit secrets or .env files.

## Critical Business Rules

- One physical item has at most one active reservation.
- One case has at most one assigned agent.
- Repeated requests must be idempotent.
- Delivery must be transactional.
- Duplicate driver reports may reference one physical item.
- AI failures must not delete passenger messages.

## Testing

- Write tests for every business feature.
- Include concurrency tests.
- Include failure and retry tests.
- AI tests must work offline using mocks.
- Run relevant tests before submitting a PR.

## Git Rules

- Work only on the assigned feature branch.
- Do not push directly to main or develop.
- Do not merge your own PR.
- Do not change unrelated files.
- Keep commits small and descriptive.

## Completion Requirements

Before declaring a task complete:

1. Implementation is finished.
2. Tests are written.
3. Relevant tests pass.
4. Documentation is updated.
5. Changes are summarized.
6. Known limitations are reported.
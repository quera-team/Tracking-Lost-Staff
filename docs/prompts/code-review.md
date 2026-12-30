Act as an independent Senior Code Reviewer.

Review the current feature branch against develop.

Focus on:

1. Correctness and business rules.
2. Security and authorization.
3. SQLAlchemy transaction handling.
4. Race conditions and concurrency.
5. Idempotency.
6. Error handling.
7. Restart recovery and stale-client behavior.
8. Test coverage.
9. Maintainability.

Check these critical rules:

- One active reservation per physical item.
- One owner per case.
- Delivery is atomic.
- Repeated requests do not create duplicates.
- Passenger data remains private.
- Internal notes and driver-private data never reach passenger or AI paths.
- AI failures do not remove stored messages.
- Stale versions and out-of-order responses cannot overwrite newer server state.

Use `docs/architecture/business-rules.md`, `security-requirements.md`, and `testing-strategy.md` as the review authority. Check `decision-register.md` before treating an unresolved decision as a defect.

Do not modify files.

Return findings ordered by severity:

CRITICAL
HIGH
MEDIUM
LOW

For every finding, include:
- File and location.
- Explanation of the problem.
- Reproduction or failure scenario.
- Recommended correction.
- Required database, API, and automated-test protection where applicable.

Do not report speculative problems as confirmed bugs.

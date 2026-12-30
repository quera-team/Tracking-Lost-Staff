Act as an independent Senior Code Reviewer.

Review the current feature branch against develop.

Focus on:

1. Correctness and business rules.
2. Security and authorization.
3. SQLAlchemy transaction handling.
4. Race conditions and concurrency.
5. Idempotency.
6. Error handling.
7. Test coverage.
8. Maintainability.

Check these critical rules:

- One active reservation per physical item.
- One owner per case.
- Delivery is atomic.
- Repeated requests do not create duplicates.
- Passenger data remains private.
- AI failures do not remove stored messages.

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

Do not report speculative problems as confirmed bugs.
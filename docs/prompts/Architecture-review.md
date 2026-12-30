Act as a Senior Software Architect.

Analyze GitHub Issue #<ISSUE_NUMBER>.

Do not modify code.

Use the canonical documents under `docs/architecture/`:
- `product-requirements.md`
- `business-rules.md`
- `domain-model.md`
- `database-design.md`
- `api-contracts.md`
- `architecture-decisions.md`
- `security-requirements.md`
- `testing-strategy.md`
- `decision-register.md`

Review:
1. Logical domain model.
2. Database relationships and constraints.
3. API contracts.
4. Transaction boundaries.
5. Authorization requirements.
6. Concurrency risks.
7. Idempotency requirements.
8. Failure handling and restart recovery.
9. Stale-client behavior.
10. Testing requirements.

Compare the proposed implementation with the canonical documents and the decision register.

Report:
- Problems
- Missing requirements
- Recommended design
- Alternatives
- Unresolved decisions

Do not invent requirements. Clearly distinguish verified facts from assumptions. Do not mark an unresolved decision as approved.

# Frontend Instructions

These instructions supplement the repository-root `AGENTS.md`. The root instructions always apply.

## Before editing
- Inspect the actual frontend structure and package manager before running commands.
- Read `docs/architecture/api-contracts.md`, `domain-model.md`, `business-rules.md`, and `security-requirements.md`.
- Check `docs/architecture/decision-register.md` before relying on an unresolved product choice.
- The frontend directory may be introduced during implementation. Do not assume a package manager or create a new lockfile before the team agrees on it.

## Architecture
- Use React and TypeScript with feature-oriented modules.
- Keep API communication in a shared service/client layer rather than scattering fetch logic across components.
- Keep feature-specific components, hooks, and state close to their feature.
- Reuse shared types generated from or aligned with the approved backend API contract.
- Keep presentation components separate from business/API orchestration.

## API and state
- Treat the backend as the authority for authentication, permissions, case ownership, reservation status, and delivery status.
- Never use client-side checks as a substitute for backend authorization.
- Handle loading, empty, error, and success states distinctly.
- Preserve unsent drafts when requests fail or a case assignment changes.
- Handle stale responses: compare resource versions and ignore older responses or SSE events that would overwrite newer server state.
- For retryable writes, reuse the same idempotency/client message ID where the API contract requires it.
- Follow `docs/architecture/security-requirements.md` for stale-client behavior and privacy boundaries.

## Chat and streaming
- Follow the documented SSE event contract.
- Handle stream completion, cancellation, provider errors, network interruption, and retry separately.
- Do not render HTML embedded in Markdown messages. Use a safe Markdown renderer and disable raw HTML.
- Do not mark an incomplete assistant response as completed.
- Stop AI streaming when the backend confirms human ownership, not merely when the support page opens.

## Security and privacy
- Do not expose internal notes, private driver details, or another passenger's information.
- Do not store API secrets in frontend environment variables or browser bundles.
- Treat all server-provided content as untrusted for rendering.

## Quality
- Follow the package scripts and lockfile already selected by the team.
- Run the available lint, type-check, build, and test commands before submitting a PR.
- Do not add dependencies without explaining why in the PR.

# Codex Multi-Agent Development Workflow

## 1. Team model

The team consists of five developers and one Project Manager. Each developer directs one primary Codex session.

| Role | Responsibilities |
|---|---|
| Project Manager | Prioritizes work, approves requirements and acceptance criteria, coordinates shared architecture and API/database contracts, resolves cross-module conflicts, and coordinates integration and release readiness. |
| Developer (five developers) | Works on individually assigned issues, has one accountable developer per issue, uses isolated branches/worktrees, coordinates shared resources before changing them, and submits PRs for human review. |

The Project Manager assigns one accountable developer per issue. Developers may work across frontend and backend. Split work by issue and file/module scope, not by technology layer.

## 2. Work intake

Every task starts as a GitHub Issue containing:
- User/business problem.
- Scope and out-of-scope items.
- Acceptance criteria.
- Accountable developer, assigned by the Project Manager.
- Priority and target date.
- Dependencies.
- API/database impact.
- Test expectations.

A developer should not start a task whose shared contract or dependency is unresolved.

## 3. Isolated worktrees

Use a separate worktree for each independent coding session. Example for issue 42:

```bash
git fetch origin
git worktree add ../Tracking-Lost-Staff-42 \
  -b feature/42-atomic-reservation origin/develop
cd ../Tracking-Lost-Staff-42
codex
```

If the branch already exists:

```bash
git fetch origin
git worktree add -b feature/42-atomic-reservation \
  ../Tracking-Lost-Staff-42 \
  origin/feature/42-atomic-reservation
```

Do not have multiple Codex write sessions share one worktree.

## 4. Branch and commit rules

- Features: `feature/<issue-number>-<short-description>`
- Bug fixes: `bugfix/<issue-number>-<short-description>`
- Use the base branch `develop`.
- Follow `.github/GITFLOW.md` for branch, commit, PR, and release authority.
- Commit format: `[TYPE] : description`.
- Keep a branch focused on one issue.

## 5. Local verification

Use the repository's actual scripts and package manager. Current Python checks are:

```bash
uv --directory backend sync --locked --group dev
uv --directory backend run ruff check .
uv --directory backend run ruff format --check .
uv --directory backend run pytest -q
```

Run the test command once the test suite exists. Frontend commands must follow the package manager and scripts selected when the frontend is added.

For database and concurrency tests, use a disposable PostgreSQL database matching the project's supported version.

## 6. Pull Request workflow

```bash
git status --short
git diff --check
git diff

git add <task-related-files>
git commit -m "[ADD] : implement atomic item reservation"
git push -u origin feature/42-atomic-reservation

gh pr create \
  --base develop \
  --title "[ADD] : implement atomic item reservation" \
  --body "Closes #42. Implements the reservation transaction and concurrency protection."
```

Then:

```bash
gh pr checks --watch
gh pr view --web
```

The PR must:
- Link the issue (`Closes #42`).
- Describe implementation and design choices.
- List database/API changes.
- Include test commands and actual results.
- State AI-agent assistance where relevant.
- Have at least one human review by a reviewer other than the assigned developer.
- Pass required CI checks.

The assigned developer must not approve or merge their own PR. Only an authorized human reviewer/maintainer merges the PR.

## 7. Integration cadence

The Project Manager coordinates integration and release readiness.

- Integrate small PRs into `develop` daily.
- Rebase/update feature branches from `develop` before final review when required.
- Do not combine unrelated features into one PR.
- Coordinate shared model/schema changes before implementation.
- Coordinate Alembic migrations through one migration steward designated by the Project Manager.
- Run the integrated application after merging cross-module changes.

## 8. Project Manager dashboard

Track these fields in GitHub Projects:
- Status: Backlog, Ready, In Progress, In Review, Testing, Done.
- Accountable developer / assignee.
- Priority: Critical, High, Medium, Low.
- Target date.
- Estimate.
- Blocking issue/dependency.

A task is Done only after it is merged and verified in the integrated application.

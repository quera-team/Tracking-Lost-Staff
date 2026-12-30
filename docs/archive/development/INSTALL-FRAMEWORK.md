# Installing the Codex Development Framework

This framework was prepared for the current `develop` branch of `quera-team/Tracking-Lost-Staff`.

## Existing files preserved
The repository already contains:
- Root `AGENTS.md`.
- `.github/GITFLOW.md`.
- `.github/ISSUE_TEMPLATE/bug_report.md`.
- `docs/architecture/`.
- `docs/prompts/`.

The framework extends the existing root instructions and does not replace the architecture documentation, README, Gitflow guide, or existing bug template.

## Files added
- `backend/AGENTS.md`
- `frontend/AGENTS.md`
- `docs/development/ai-agent-policy.md`
- `docs/development/coding-standards.md`
- `docs/development/codex-task-template.md`
- `docs/development/multi-agent-workflow.md`
- `.github/ISSUE_TEMPLATE/feature_request.yml`
- `.github/pull_request_template.md`
- `.github/CODEOWNERS`
- `.github/workflows/ci.yml`

## Apply
1. Create a local branch from the latest `develop`.
2. Extract/copy the framework files into the repository root.
3. Review the updated root `AGENTS.md`.
4. Review the CI workflow against the current `pyproject.toml` and `uv.lock`.
5. Replace the CODEOWNERS examples with actual GitHub usernames or team slugs.
6. Commit and open a PR targeting `develop`.

## Local commands

```bash
git switch develop
git pull --ff-only origin develop
git switch -c chore/codex-team-framework

# Copy the extracted framework contents into this repository.
# Inspect before staging:
git status --short
git diff --check
git diff

git add AGENTS.md backend frontend docs/development .github
git commit -m "[ADD] : add Codex team development framework"
git push -u origin chore/codex-team-framework

gh pr create --base develop \
  --title "[ADD] : add Codex team development framework" \
  --body "Adds repository-specific Codex instructions, collaboration policy, issue/PR templates, and Python CI."
```

## Repository-specific notes
- Python is currently configured as 3.12 in `.python-version`.
- Dependencies are managed by `pyproject.toml` and `uv.lock`.
- The current tree does not yet contain a `frontend/` application or a `backend/` package. Nested instructions are ready for those directories when they are introduced.
- The CI workflow initially runs Python lint/format checks. It runs pytest when Python test files are present.
- A frontend CI job should be added once the team commits a frontend package manifest and lockfile.
- CODEOWNERS contains commented examples only because actual developer GitHub usernames/team slugs were not supplied. It does not enforce ownership until configured.

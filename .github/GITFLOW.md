# Gitflow Workflow

## 1. Overview

This project follows a Gitflow-based branching strategy to maintain a clean, organized, and predictable development workflow.

The main branches are:

| Branch | Purpose |
|---|---|
| `main` | Production-ready code. |
| `develop` | Integration branch for ongoing development. |

Supporting branches:

| Branch | Purpose | Base Branch | Merge Target |
|---|---|---|---|
| `feature/*` | New features | `develop` | `develop` |
| `bugfix/*` | Bug fixes | `develop` | `develop` |
| `release/*` | Prepare a new release | `develop` | `main` and `develop` |
| `hotfix/*` | Critical production fixes | `main` | `main` and `develop` |

---

## 2. Branch Naming Convention

Use lowercase names with hyphens to separate words. Feature and bugfix branches include the GitHub issue number so they match `docs/development/multi-agent-workflow.md`.

### Feature
```bash
feature/42-add-user-authentication
feature/57-implement-logging
```

### Bugfix
```bash
bugfix/63-fix-null-pointer
bugfix/71-resolve-connection-timeout
```

### Release
```bash
release/v1.2.0
release/v2.0.0
```

### Hotfix
```bash
hotfix/fix-production-crash
hotfix/security-patch
```

### Example: Creating a feature branch

```bash
git checkout develop
git pull origin develop
git checkout -b feature/42-add-user-authentication
```

---

## 3. Commit Message Convention

All commit messages MUST follow this format:

```text
[TYPE] : description
```

### Commit Types

| Type | Description | Example |
|---|---|---|
| `[ADD]` | Add a new feature, functionality, or file. | `[ADD] : implement user authentication` |
| `[MOD]` | Modify existing functionality or behavior. | `[MOD] : update connection timeout` |
| `[REM]` | Remove unused code, files, or functionality. | `[REM] : remove deprecated API endpoint` |
| `[UPD]` | Update dependencies, configurations, documentation, or versions. | `[UPD] : upgrade FastAPI dependency` |
| `[REFF]` | Refactor code without changing its external behavior. | `[REFF] : refactor user service` |

### Commit Rules

1. Always use one of the defined commit types.
2. Write descriptions in English.
3. Keep descriptions short and meaningful.
4. Use imperative verbs (add, fix, update, remove, refactor).
5. Do not end commit messages with a period.
6. Each commit should represent one logical change.

### Examples

```bash
git commit -m "[ADD] : implement authentication middleware"
git commit -m "[MOD] : change database connection settings"
git commit -m "[REM] : remove unused configuration"
git commit -m "[UPD] : update project dependencies"
git commit -m "[REFF] : refactor repository layer"
```

---

## 4. Feature Development Workflow

All new features MUST be developed in feature branches.

### Steps

**1. Update develop**

```bash
git checkout develop
git pull origin develop
```

**2. Create a feature branch**

```bash
git checkout -b feature/42-feature-name
```

**3. Implement and commit changes**

```bash
git add .
git commit -m "[ADD] : implement feature description"
```

**4. Push the branch**

```bash
git push -u origin feature/42-feature-name
```

**5. Create a Pull Request**

Create a Pull Request with:

- Base branch: `develop`
- Compare branch: `feature/42-feature-name`

**6. Review and merge**

- Ensure required CI/CD checks pass.
- Obtain approval from an independent human reviewer other than the PR author.
- Resolve all requested changes.
- Merge the Pull Request into `develop` only after independent human approval and required checks pass.

**7. Delete the feature branch**

Delete the branch after successful merging.

---

## 5. Bugfix Workflow

For regular bug fixes:

```bash
git checkout develop
git pull origin develop
git checkout -b bugfix/63-bug-description
```

After fixing the issue:

```bash
git add .
git commit -m "[MOD] : fix connection timeout"
git push -u origin bugfix/63-bug-description
```

Create a Pull Request targeting `develop`.

---

## 6. Release Workflow

Release branches are used to prepare a production release.

### Steps

**1. Create a release branch**

```bash
git checkout develop
git pull origin develop
git checkout -b release/v1.2.0
```

**2. Prepare the release**

- Update version numbers.
- Update release documentation.
- Fix release-related bugs.
- Run tests.
- Avoid adding new features.

**3. Merge into main**

Create a Pull Request targeting `main`.

After approval by an independent human reviewer other than the PR author and successful required CI/CD checks, merge it.

**4. Create a release tag**

```bash
git checkout main
git pull origin main
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```

**5. Merge back into develop**

Create a Pull Request from the release branch targeting `develop`. After approval by an independent human reviewer other than the PR author and successful required CI/CD checks, merge it to ensure release changes are preserved.

**6. Delete the release branch**

---

## 7. Hotfix Workflow

Hotfix branches are reserved for critical production issues.

### Steps

**1. Create a hotfix branch**

```bash
git checkout main
git pull origin main
git checkout -b hotfix/fix-critical-issue
```

**2. Implement the fix**

```bash
git add .
git commit -m "[MOD] : fix critical production issue"
git push -u origin hotfix/fix-critical-issue
```

**3. Create Pull Requests**

Create Pull Requests targeting:

- `main`
- `develop`

Ensure both branches receive the fix.

**4. Release a patch version**

For example:

```bash
git tag -a v1.2.1 -m "Hotfix v1.2.1"
git push origin v1.2.1
```

**5. Delete the hotfix branch**

---

## 8. Pull Request Guidelines

Every Pull Request MUST:

- Have a descriptive title.
- Reference the related issue (if applicable).
- Explain what changed and why.
- Include testing information.
- Pass all automated tests, linting, formatting, and required CI/CD checks.
- Receive approval from an independent human reviewer other than the PR author before merging.
- Not be approved or merged by the PR author; authors cannot approve or merge their own PRs.
- Treat AI-agent review comments as advisory; AI-agent reviews cannot replace human approval.

### Pull Request Title Examples

```text
[ADD] : implement user authentication
[MOD] : fix database connection handling
[REFF] : refactor HTTP client
[UPD] : upgrade dependencies
```

### Merge Strategy

Preferred merge strategy:

- Squash and merge for feature and bugfix branches.
- Merge commits for release and hotfix branches when needed to preserve branch history.

---

## 9. General Git Rules

1. Never commit or push directly to `main` or `develop`.
2. All changes must enter `main` and `develop` through Pull Requests; never bypass review through informal authorization.
3. Always pull the latest base branch before creating a new branch.
4. Keep branches focused on a single task.
5. Do not push unfinished or untested code to shared branches.
6. Resolve merge conflicts before requesting final approval.
7. Delete merged branches.
8. Keep `main` production-ready.
9. Keep `develop` stable and integration-ready.
10. Never force-push to `main` or `develop`.

---

## 10. Branch Protection

Recommended GitHub branch protection rules:

### main

- Require Pull Request before merging.
- Require approval from an independent human reviewer other than the PR author.
- Require required CI/CD checks to pass.
- Restrict direct pushes.
- Disable force pushes.
- Disable branch deletion.

### develop

- Require Pull Request before merging.
- Require approval from an independent human reviewer other than the PR author.
- Require required CI/CD checks to pass.
- Restrict direct pushes.
- Disable force pushes.

---

## 11. Complete Workflow Summary

```text
                    ┌──────────────┐
                    │     main     │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   develop    │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
         feature/*     bugfix/*     release/*
              │            │            │
              └────────────┴────────────┘
                           │
                           ▼
                        develop
                           │
                           ▼
                          main

         hotfix/* starts from main
         and merges back into main
         and develop.
```

---

## 12. Versioning Convention

Use Semantic Versioning:

```text
MAJOR.MINOR.PATCH
```

| Component | Description | Example |
|---|---|---|
| MAJOR | Breaking changes | `2.0.0` |
| MINOR | Backward-compatible new features | `1.3.0` |
| PATCH | Backward-compatible bug fixes | `1.2.1` |

Release tags must follow this format:

```text
v1.0.0
v1.1.0
v1.1.1
v2.0.0
```

---

**End of Gitflow Guidelines**

status: in_progress

# PR-001: Core Sync Logic and Tests

## 1. Objective
Implement the core GitHub synchronization logic (`scripts/sync.py`) to automate repository creation, remote configuration, and code pushing using the `gh` CLI and `git`.

## 2. Scope & Implementation Details
- Create a Python script that accepts a `--project-dir` argument.
- Implement project discovery to extract the repository name from the basename of the project directory.
- Verify the target directory is a valid Git repository before proceeding.
- Verify authentication status via `gh auth status`.
- Handle remote lifecycle:
  - If no `origin` remote exists, check if the repo exists on GitHub. If not, create it using `gh repo create [NAME] --public --source=. --remote=origin`.
  - If `origin` exists, ensure it points to the correct URL.
- Execute an atomic push (`git push origin master` and tags).
- Ensure graceful error handling (e.g., idempotency when repo already exists, network failures) and clear logging (Created vs. Updated).

## 3. TDD & Acceptance Criteria
- Unit tests must verify extraction of repo names from various path formats.
- Mocked integration tests must verify the correct `gh` and `git` commands/flags are constructed and executed (e.g., creation vs. pushing).
- The script must fail gracefully if the directory is not a git repo or if `gh auth status` fails.
- All tests must pass.

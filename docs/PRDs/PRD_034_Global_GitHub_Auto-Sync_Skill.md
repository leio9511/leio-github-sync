# PRD: Global GitHub Auto-Sync AgentSkill (PRD-034)

## Context
Currently, we lack an automated way to sync local projects in `/root/.openclaw/workspace/projects/` to GitHub. This PRD defines a global AgentSkill `leio-github-sync` that uses the GitHub CLI (`gh`) to automate repository creation, remote configuration, and code pushing. This is the first step towards a fully automated GitOps workflow.

## Requirements

### 1. Unified Sync Logic (scripts/sync.py)
- **Input**: Accepts a mandatory `--project-dir` (absolute path) parameter.
- **Project Discovery**: Automatically determines the repository name from the `basename` of the project directory.
- **Authentication Check**: Verifies that `gh auth status` is valid before proceeding.
- **Remote Lifecycle Management**:
    - If no remote named `origin` exists: Check if a repository with the same name exists on the user's GitHub. If not, create it via `gh repo create [NAME] --public --source=. --remote=origin`.
    - If `origin` exists: Ensure it points to the correct GitHub URL.
- **Atomic Push**: Execute `git push origin master` (and optionally tags).

### 2. Standard AgentSkill Interface (SKILL.md)
- Define a tool `sync_to_github` that takes `project_dir` as an argument.
- The tool should be a simple wrapper around the `scripts/sync.py` execution.

### 3. Safety & Robustness
- **Git Boundary**: The script must verify the target directory is a valid Git repository before attempting any sync.
- **Error Handling**: Gracefully handle network failures or "Repository already exists" scenarios (idempotency).

## Architecture
- **Archetype**: Follows the `AgentSkill_Archetype`.
- **Runtime**: Designed to be deployed to `~/.openclaw/skills/leio-github-sync/`.

## Test Strategy
- **Unit Test**: Test the extraction of repo names from various path formats.
- **Mocked Integration Test**: Mock the `gh` command and verify the correct flags (`--public`, `--source`, etc.) are passed during creation vs. pushing.

## Acceptance Criteria
- [ ] `leio-github-sync` can be successfully deployed as an OpenClaw Skill.
- [ ] Running the skill against a new local project automatically creates a matching public repo on GitHub.
- [ ] Running the skill against an existing repo updates the remote without errors.
- [ ] The script provides clear logging of its actions (Created vs. Updated).

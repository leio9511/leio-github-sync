# leio-github-sync

Global GitHub Auto-Sync AgentSkill for OpenClaw.

## Description
This skill automates the process of synchronizing local Git projects to GitHub. It handles repository creation, remote configuration, and code pushing.

## Tools

### sync_to_github
Synchronizes a local Git repository to GitHub.

**Parameters:**
- `project_dir` (string, required): The absolute path to the local project directory.

**Example Usage:**
```bash
python3 scripts/sync.py --project-dir /root/.openclaw/workspace/projects/my-project
```

## Security & Guardrails
- **Git Boundary**: The script verifies the target directory is a valid Git repository before attempting any sync.
- **Authentication**: Requires a pre-authenticated GitHub CLI (`gh`).
- **Public Visibility**: Repositories created via this tool are set to `public` by default.
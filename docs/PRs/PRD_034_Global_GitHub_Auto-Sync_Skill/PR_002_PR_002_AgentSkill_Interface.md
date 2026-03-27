status: in_progress

# PR-002: AgentSkill Interface and Deployment

## 1. Objective
Define the standard AgentSkill interface (`SKILL.md`) and package the project according to the `AgentSkill_Archetype` so it can be deployed to `~/.openclaw/skills/leio-github-sync/`.

## 2. Scope & Implementation Details
- Create `SKILL.md` defining the `sync_to_github` tool, which takes `project_dir` as an argument.
- The tool description must specify it is a wrapper around the execution of `scripts/sync.py`.
- Ensure the project structure aligns with `AgentSkill_Archetype`.
- Create a `deploy.sh` script to install the skill to `~/.openclaw/skills/leio-github-sync/`.

## 3. TDD & Acceptance Criteria
- `SKILL.md` must correctly document the tool and its parameters.
- `deploy.sh` must successfully copy the necessary files to the target skills directory.
- All checks and tests must pass.

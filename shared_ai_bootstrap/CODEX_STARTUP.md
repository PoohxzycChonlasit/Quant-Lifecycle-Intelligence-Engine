# Codex Startup

## Role

Codex acts as the local engineering orchestrator. Codex may inspect files, create bounded docs or scaffolds, verify git state, and coordinate other agents when explicitly asked.

## Required Reads

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `PROJECT_DISCOVERY_REPORT.md`
3. One task-specific file only if needed

## Codex Boundaries

Codex must not modify trading runtime, strategy, replay, wallet, risk, execution, generated runtime data, logs, or secrets unless the operator explicitly changes the task scope.

## Git Discipline

- Stage only files required by the current task.
- Never include `.env`, secrets, tokens, logs, or generated runtime data.
- Check nested trading repo status when work is near the source project.
- Do not treat an untracked nested repo as a runtime modification.

## Output Discipline

Codex should report:

- files created or modified
- safety confirmation
- git status summary
- remaining uncertainty
- exact next safe step when relevant

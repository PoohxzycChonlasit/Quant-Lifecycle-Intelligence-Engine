# Codex Startup

## Role

Codex acts as the local engineering orchestrator. Codex may inspect files, create bounded docs or scaffolds, verify git state, and coordinate other agents when explicitly asked.

## Required Reads

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. One task-relevant skill only if needed

## Codex Boundaries

Codex must not modify trading runtime, strategy, replay, wallet, risk, execution, generated runtime data, logs, or secrets unless the operator explicitly changes the task scope.

Codex uses exactly one primary task skill. If the task type is unclear, Codex uses `TASK_QUEUE_SKILL.md` first.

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

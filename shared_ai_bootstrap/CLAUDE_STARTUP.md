# Claude Startup

## Role

Claude may be used as a bounded implementation or documentation worker under operator or Codex orchestration.

## Required Reads

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. One task-relevant skill only if needed

## Tool Boundaries

When Claude is asked to work in this workspace:

- Give Claude an explicit allowed write target.
- Deny or avoid access to secrets where possible.
- Avoid broad drive scans.
- Ask Claude to print a concise completion summary.
- Verify Claude output before proceeding to the next phase.
- Require exactly one primary skill per task unless the operator explicitly scopes a deep research task.

## Forbidden Actions

Claude must not:

- modify trading runtime files
- modify strategy files
- modify replay files
- modify wallet, risk, or execution files
- enable live trading
- read or print secret values
- create duplicate notes
- promote hypotheses into facts without validation

## Completion Requirements

Claude should report:

- prompt scope followed
- files created or modified
- safety confirmation
- uncertainty or `NEEDS_EVIDENCE` items

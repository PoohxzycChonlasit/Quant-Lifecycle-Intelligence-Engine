# Skill Usage Audit

## Purpose

Document Hermes' deterministic audit for AI startup discipline and skill routing compliance.

## Activation Trigger

Use when checking whether AI agents are following the required startup order and correct skill routing before work.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `shared_ai_bootstrap/SKILL_ROUTING_PROTOCOL.md`
4. `obsidian_quant_research_os/13_SKILLS/SKILL_ROUTER_STATUS.md`
5. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Inputs

- Startup files
- Bootstrap and Obsidian `SKILL.md`
- Skill router status and routing table
- Skill files in the fixed routing list
- Compact state

## Workflow

1. Run `hermes_worker.py --skill-audit`.
2. Review skill file section completeness.
3. Review startup compliance checks.
4. Confirm default fallback is `TASK_QUEUE_SKILL.md`.
5. Confirm no skill claims runtime authority, live trading authority, or strategy mutation authority.

## Evidence Requirements

The audit must cite fixed files only and must not use a broad vault scan.

## Output Format

Reports include skills checked, skills OK, cautions, missing files, startup compliance status, and next audit action.

## Failure Modes

- Missing skill file.
- Missing required section.
- Startup protocol does not reference `SKILL.md`.
- Skill router summary missing from compact state.
- Unsafe runtime authority claim detected.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime behavior, replay logic, wallet/risk/strategy/execution code, logs, or secrets.

## Safety Rules

No model call. No broad vault scan. No autonomous execution. No runtime authority.

## Next Action

Run `hermes_worker.py --startup-compliance` for an operator-facing compliance snapshot.

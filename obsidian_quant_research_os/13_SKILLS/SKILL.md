---
name: quant-research-skills-entrypoint
description: Use as the Obsidian skill entrypoint for selecting one Quant Research OS task skill.
---

# Quant Research Skills Entrypoint

## Purpose

Route an AI agent to exactly one primary research skill for the current task.

## Activation Trigger

Use after the four-file startup sequence when the task needs research guidance from the Obsidian skill layer.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`
5. `13_SKILLS/RESEARCH_SKILLS_INDEX.md`

## Inputs

- Task statement
- Compact state
- Master index
- Allowed write targets

## Workflow

1. Identify the task category.
2. Pick exactly one primary skill.
3. Use `TASK_QUEUE_SKILL.md` if the category is unclear.
4. Use supporting notes only if they fit the context budget.
5. Stop if the task implies runtime authority.

## Evidence Requirements

Use evidence files, reports, indexes, and operator-reviewed dashboards. Mark all unsupported claims as `NEEDS_EVIDENCE`.

## Output Format

Report selected skill, files read, files created or modified, evidence basis, uncertainty, safety status, and next action.

## Failure Modes

- Multiple primary skills selected.
- Skill used to justify runtime edits.
- Task scope expands beyond the budget.
- Duplicate note creation.

## Do-Not-Touch Boundaries

Do not modify runtime, strategy, replay, wallet, risk, execution, logs, secrets, or source project files.

## Safety Rules

Skills are advisory. They do not authorize live trading, paper trading, replay execution, model calls, fact promotion, or source-project writes.

## Next Action

Open `RESEARCH_SKILLS_INDEX.md` and choose the single primary skill for the task.

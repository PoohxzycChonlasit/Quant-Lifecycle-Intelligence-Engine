# Skill Router

## Purpose

Document Hermes deterministic task-to-skill selection for AI workflow routing.

## Activation Trigger

Use when an operator task must be mapped to one primary skill before reading task-specific files.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os/13_SKILLS/RESEARCH_SKILLS_INDEX.md`

## Inputs

- Task text
- Routing keywords
- Skill routing table
- Context budget

## Workflow

1. Run `hermes_worker.py --route-skill "task text"`.
2. Inspect `primary_skill`.
3. Use only the listed allowed files unless the operator expands scope.
4. Treat `intentionally_ignored_files` as context guardrails.
5. If the task is unclear, accept the default `TASK_QUEUE_SKILL.md`.

## Evidence Requirements

Routing is based on deterministic keyword matches and must show its reason. No model inference is used.

## Output Format

The CLI prints primary skill, supporting skills, reason, allowed files, ignored files, and context budget.

## Failure Modes

- Keyword collision creates a supporting skill that is mistaken for primary.
- Agent reads ignored files anyway.
- Skill choice is treated as execution authority.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime behavior, replay logic, wallet/risk/strategy/execution code, logs, or secrets.

## Safety Rules

No model call. No broad vault scan. No runtime authority. No autonomous execution.

## Next Action

Use the selected primary skill and stay within the allowed file list.

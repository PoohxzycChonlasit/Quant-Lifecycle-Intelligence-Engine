# Skill Routing Protocol

## Purpose

Define how every AI task maps to exactly one primary Quant Research OS skill before task-specific work begins.

## Activation Trigger

Use after the universal startup sequence when an agent has the operator task text and needs to select task guidance.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`
5. `obsidian_quant_research_os/13_SKILLS/RESEARCH_SKILLS_INDEX.md`

## Inputs

- Operator task text
- Allowed write targets
- Context budget
- Current compact state

## Workflow

1. Normalize the task text.
2. Match deterministic keywords to the routing table.
3. Select exactly one primary skill.
4. Add up to two supporting skills only if keyword evidence exists.
5. If no deterministic match exists, default to `TASK_QUEUE_SKILL.md`.
6. Confirm that skill choice does not authorize runtime changes.

## Evidence Requirements

Routing must state the matched keywords or state that it defaulted due to no deterministic match.

## Output Format

Routing output must include:

- `primary_skill`
- `supporting_skills`
- `reason`
- `allowed_files`
- `intentionally_ignored_files`
- `context_budget`

## Failure Modes

- Multiple primary skills.
- Skill choice used as permission to modify runtime.
- Broad vault scan used to pick a skill.
- Ambiguous task routed without defaulting to `TASK_QUEUE_SKILL.md`.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime behavior, replay logic, wallet/risk/strategy/execution code, logs, or secrets.

## Safety Rules

- Skills are guidance only.
- Exactly one primary skill is allowed.
- Supporting skills are limited to two.
- Full vault scan is forbidden.
- Model calls are not required for routing.

## Next Action

Run `hermes_worker.py --route-skill "task text"` or select the matching skill manually from `SKILL_ROUTING_TABLE.md`.

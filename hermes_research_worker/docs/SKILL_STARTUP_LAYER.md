# Skill Startup Layer

## Purpose

Document the universal skill startup layer and Hermes' bounded `--skills-status` check.

## Activation Trigger

Use when validating whether the Quant Research OS skill layer exists and is ready for AI agent startup.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`

## Inputs

- Skill files under `shared_ai_bootstrap`
- Skill files under `obsidian_quant_research_os/13_SKILLS`
- Hermes CLI status check

## Workflow

1. Read the four-file startup order.
2. Select exactly one primary task skill.
3. Run `hermes_worker.py --skills-status` when a bounded status check is needed.
4. Review `obsidian_quant_research_os/13_SKILLS/SKILL_STATUS.md`.

## Evidence Requirements

Skill readiness requires each skill file to exist and include the required procedural sections.

## Output Format

Report skill file count, OK count, caution count, missing count, startup order, and safety status.

## Failure Modes

- Skill status check reads broad vault contents.
- Skill docs are treated as runtime authorization.
- Agents choose multiple primary skills.
- Startup order drifts from the four-file rule.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime behavior, replay logic, wallet, risk, strategy, execution, logs, or secrets.

## Safety Rules

Skills are guidance only. They do not authorize runtime changes, fact promotion, model calls, replay execution, or autonomous trading.

## Next Action

Run `..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --skills-status` from `hermes_research_worker`.

# AI Workflow Compliance Checklist

## Purpose

Provide a quick operator and agent checklist for verifying startup discipline and skill routing before AI work begins.

## Activation Trigger

Use before assigning or accepting a research, writing, analysis, or implementation task in the Quant workspace.

## Read-First Files

1. `START_HERE_FOR_ALL_AGENTS.md`
2. `SKILL.md`
3. `SKILL_ROUTING_PROTOCOL.md`
4. `obsidian_quant_research_os/13_SKILLS/SKILL_ROUTER_STATUS.md`

## Inputs

- Operator task text
- Allowed write targets
- Skill router status
- Startup compliance report

## Workflow

1. Confirm the four-file startup order was followed.
2. Confirm exactly one primary skill was selected.
3. Confirm supporting skills are limited to two.
4. Confirm allowed write targets are outside protected trading runtime.
5. Confirm no full vault scan is requested.
6. Confirm no model call or autonomous execution is required.
7. Run `hermes_worker.py --skill-audit` when compliance needs a fresh report.

## Evidence Requirements

Compliance requires the audit report to show existing startup files, existing skill router status, existing routing table, required skill sections, and no runtime authority claims.

## Output Format

Record status as `COMPLIANT` or `NEEDS_REVIEW`, with cautions, missing items, selected skill, allowed files, ignored files, and next action.

## Failure Modes

- Agent starts from task-specific notes before startup files.
- More than one primary skill is used.
- Skill file claims runtime authority.
- Startup protocol drifts from the four-file order.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime behavior, replay logic, wallet/risk/strategy/execution code, logs, or secrets.

## Safety Rules

- Skills are guidance only.
- Skill choice does not authorize runtime changes.
- Hypotheses are not facts.
- Full vault scan is forbidden without operator approval.

## Next Action

Use `hermes_worker.py --startup-compliance` and review `obsidian_quant_research_os/09_OPERATOR/AI_WORKFLOW_COMPLIANCE.md`.

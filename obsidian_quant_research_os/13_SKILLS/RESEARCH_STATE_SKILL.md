# Research State Skill

## Purpose

Guide derived research state summaries, maturity scoring, blockers, and next best research actions.

## Activation Trigger

Use for research phase, maturity, active blockers, next actions, and dashboard state tasks.

## Read-First Files

1. `00_DASHBOARD/RESEARCH_STATE.md`
2. `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
3. `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`
4. `90_MASTER_INDEX/SEMANTIC_ENTITY_REGISTRY.md`

## Inputs

- Evidence promotion summaries
- Semantic registry
- Memory health
- Task queue
- Compact state

## Workflow

1. Derive state from existing reports only.
2. List missing inputs explicitly.
3. Preserve FACT count exactly as reported.
4. Rank next actions by evidence value and safety relevance.
5. Avoid creating runtime instructions.

## Evidence Requirements

Research state must cite source dashboards or reports and must not label any claim as FACT unless evidence promotion says FACT.

## Output Format

Include current phase, evidence maturity, strongest claims, weak signals, replay needs, OOS needs, blockers, maturity score, safety status, and next actions.

## Failure Modes

- Derived state presented as source evidence.
- FACT count inflated.
- Missing inputs hidden.
- Runtime actions suggested.

## Do-Not-Touch Boundaries

Do not write to runtime research state, source project runtime paths, replay logic, strategy, wallet, risk, execution, or secrets.

## Safety Rules

Derived state only. No model call. No runtime authority. Preserve uncertainty.

## Next Action

Update operator-facing dashboard summaries or point to the next safe evidence collection task.

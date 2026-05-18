# Market Memory Skill

## Purpose

Guide safe extraction of recurring market conditions and reusable market memory from validated research evidence.

## Activation Trigger

Use for market memory notes, recurring condition summaries, regime observations, and historical pattern curation.

## Read-First Files

1. `07_MARKET_MEMORY`
2. `00_DASHBOARD/RESEARCH_STATE.md`
3. `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`
4. `04_REPLAY/REPLAY_RESULT_INDEX.md`

## Inputs

- Replay evidence summaries
- OOS summaries
- Research state
- Evidence maturity reports
- Operator notes

## Workflow

1. Identify recurring condition candidate.
2. Verify evidence source and date range.
3. Separate market observation from trading edge.
4. Mark confidence and uncertainty.
5. Link to related entities and contradictions.

## Evidence Requirements

Market memory needs date coverage, source reports, observed condition, affected entities, evidence strength, uncertainty, and next validation step.

## Output Format

Use condition, date range, source notes, related entities, observed behavior, confidence, uncertainty, non-edge cautions, and next action.

## Failure Modes

- Recurring condition treated as strategy edge.
- Single-session pattern overgeneralized.
- Missing date coverage.
- Runtime feedback loop created.

## Do-Not-Touch Boundaries

Do not modify strategy, runtime, replay logic, wallet, risk, execution, logs, secrets, or source project files.

## Safety Rules

Market memory is research memory only. It does not authorize trading decisions.

## Next Action

Add or update a bounded market memory note only when source evidence and write target are explicit.

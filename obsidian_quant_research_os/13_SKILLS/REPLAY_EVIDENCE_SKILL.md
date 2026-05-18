# Replay Evidence Skill

## Purpose

Guide safe replay evidence mapping, planning, approval review, and result intake without executing replay jobs.

## Activation Trigger

Use for tasks involving replay evidence maps, command plans, approval dashboards, replay result intake, or replay collection queues.

## Read-First Files

1. `04_REPLAY/REPLAY_EVIDENCE_MAP.md`
2. `04_REPLAY/REPLAY_COMMAND_PLAN.md`
3. `09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`
4. `09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`

## Inputs

- Weak signal records
- Replay command plans
- Operator approval status
- Manual result files in `04_REPLAY/manual_results`

## Workflow

1. Confirm the task is research-only.
2. Read only the mapped replay files needed for the task.
3. Prefer indexes and summaries over large files.
4. Respect the 2 MB file cap for intake.
5. Write only replay research reports or operator review queues.

## Evidence Requirements

Evidence must include source path, plan id or weak signal id when available, evidence type, support classification, uncertainty, and next validation step.

## Output Format

Use tables with plan id, weak signal id, source path, evidence type, support status, blockers, and next operator action.

## Failure Modes

- Running replay commands.
- Reading huge logs fully.
- Treating a replay result as a fact.
- Approving a replay plan automatically.

## Do-Not-Touch Boundaries

Do not modify replay code, runtime data, strategy code, wallet/risk/execution files, or source project files.

## Safety Rules

No replay execution. No runtime writes. No FACTS.md update. No model call. No autonomous trading.

## Next Action

Use the replay queue or result intake report to identify the next operator-reviewed replay evidence action.

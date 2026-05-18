# Task Queue Skill

## Purpose

Guide advisory research task queue creation, task utility scoring, and next operator action selection.

## Activation Trigger

Use when the task type is unclear or when ranking research work by utility, safety, and evidence value.

## Read-First Files

1. `09_OPERATOR/RESEARCH_TASK_QUEUE.md`
2. `09_OPERATOR/TASK_UTILITY_SCORECARD.md`
3. `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
4. `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`

## Inputs

- Current blockers
- Weak signals
- Missing evidence
- Contradictions
- Operator queues

## Workflow

1. Convert research needs into advisory tasks.
2. Score by evidence value, safety relevance, blocker severity, promotion potential, contradiction pressure, age, dependency status, and low-risk/high-value preference.
3. Block tasks with missing prerequisites.
4. Never mark a task done without evidence.

## Evidence Requirements

Every task must cite the source report, dashboard, or note that created the task.

## Output Format

Use task id, title, category, related entity, reason, utility score, safety relevance, evidence needed, dependencies, status, next action, and source.

## Failure Modes

- Queue treated as execution authority.
- Runtime instructions created.
- Completed status assigned without evidence.
- Dependency blockers ignored.

## Do-Not-Touch Boundaries

Do not modify runtime, strategy, replay, wallet, risk, execution, logs, or secrets.

## Safety Rules

The queue is advisory only. No execution authority. No autonomous action.

## Next Action

Select the highest-utility safe research task or request operator clarification when scope is unclear.

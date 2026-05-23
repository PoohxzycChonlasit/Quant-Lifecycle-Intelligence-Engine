# Research Skills Index

## Purpose

Map Quant Research OS task types to one primary skill file.

## Activation Trigger

Use when an AI agent needs to choose a task skill after startup.

## Read-First Files

1. `shared_ai_bootstrap/SKILL.md`
2. `90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
3. `90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`

## Inputs

- Operator task
- Current research state
- Allowed write targets

## Workflow

1. Match the task to the routing table.
2. Select exactly one primary skill.
3. If no match is clear, select `TASK_QUEUE_SKILL.md`.
4. Do not read every skill file.
5. For deterministic CLI routing, use [[SKILL_ROUTER]] and [[SKILL_ROUTING_TABLE]].

## Evidence Requirements

Every skill output must cite source notes, reports, or dashboards and preserve uncertainty.

## Output Format

State the selected skill, reason, allowed reads, allowed writes, and next safe action.

## Skill Routing

| Task Type | Primary Skill |
|---|---|
| Replay evidence mapping, replay result intake, replay review | `REPLAY_EVIDENCE_SKILL.md` |
| Claim maturity, promotion candidates, weak signals | `EVIDENCE_PROMOTION_SKILL.md` |
| Current research phase, maturity, blockers, next actions | `RESEARCH_STATE_SKILL.md` |
| Task ranking, operator queue, next task | `TASK_QUEUE_SKILL.md` |
| Entity registry, related notes, orphan notes | `SEMANTIC_LINKING_SKILL.md` |
| Conflicting evidence, rejected claims | `CONTRADICTION_REVIEW_SKILL.md` |
| Recurring market conditions, memory extraction | `MARKET_MEMORY_SKILL.md` |
| Shared memory governance, durable decision context, gBrain continuity | `shared_ai_bootstrap/MEMORY_POLICY.md` and `shared_ai_bootstrap/GBRAIN_ARCHITECTURE.md` as advisory references; use exactly one task skill for execution |

## Router Links

- [[SKILL_ROUTER]]
- [[SKILL_ROUTING_TABLE]]
- [[SKILL_ROUTER_STATUS]]

## Failure Modes

- Reading all skills instead of the one selected.
- Selecting a skill that exceeds the allowed write target.
- Treating routing as permission to run tools outside scope.

## Do-Not-Touch Boundaries

Do not modify trading repo files, runtime data, replay logic, strategies, wallet/risk/execution code, or secrets.

Phase 57C shared memory references do not authorize protected runtime repo scans, replay execution, trading actions, truth promotion, or broad vault rewriting.

## Safety Rules

Use exactly one primary skill. Startup max is 4 files. Normal task max is 7 files. Deep research requires operator approval.

## Next Action

Open the selected skill and proceed with bounded reads.

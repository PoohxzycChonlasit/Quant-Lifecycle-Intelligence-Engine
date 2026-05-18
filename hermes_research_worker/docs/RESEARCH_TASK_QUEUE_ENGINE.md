# Research Task Queue Engine

## Purpose

Define the Phase 10 Hermes Research Task Queue + Utility Engine v1.

The engine ranks advisory research tasks so the operator can decide what research action matters most next.

## Scope

- Research planning only.
- Operator dashboard output only.
- No trading runtime authority.
- No autonomous execution.
- No model calls.
- No broad vault scan.

## Inputs

- `obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md`
- `obsidian_quant_research_os/00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`

## Outputs

- `obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md`
- `obsidian_quant_research_os/09_OPERATOR/TASK_UTILITY_SCORECARD.md`
- `obsidian_quant_research_os/09_OPERATOR/BLOCKED_TASKS.md`
- `obsidian_quant_research_os/09_OPERATOR/COMPLETED_TASKS.md`
- `obsidian_quant_research_os/09_OPERATOR/NEXT_OPERATOR_ACTION.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Task Fields

- `task_id`
- `title`
- `category`
- `related_entity`
- `reason`
- `utility_score`
- `safety_relevance`
- `evidence_needed`
- `dependencies`
- `status`
- `next_action`
- `source`

## Categories

- `REPLAY_COLLECTION`
- `OOS_VALIDATION`
- `CONTRADICTION_REVIEW`
- `KNOWLEDGE_CURATION`
- `SEMANTIC_LINKING`
- `MARKET_MEMORY_EXTRACTION`
- `RUNTIME_EVIDENCE_MAPPING`
- `OPERATOR_REVIEW`

## Utility Scoring

The score is deterministic and uses:

- evidence value
- safety relevance
- blocker severity
- promotion potential
- contradiction pressure
- task age
- dependency status
- expected research impact
- low-risk/high-value preference

Scores are advisory. They do not authorize execution.

## Rules

- Queue is advisory only.
- Highest priority should favor replay evidence collection while all claims remain weak signals.
- Tasks requiring missing evidence must be `BLOCKED`.
- `DONE` is never assigned without evidence/source.
- Hypotheses and weak signals remain uncertain.
- Runtime instructions must not be created.
- The engine must not modify source project runtime, replay, wallet, risk, strategy, or execution files.

## CLI

```powershell
python hermes_worker.py --task-queue
python hermes_worker.py --next-task
```

Both commands write only the operator queue dashboards and compact-state summary.

## Failure Modes

| Failure | Result | Mitigation |
|---|---|---|
| Queue treated as execution plan | Runtime authority leak | Label all tasks advisory only |
| Task marked done without evidence | False progress | Keep completed list empty unless evidence/source exists |
| OOS task created before replay evidence | Premature validation | Mark OOS as blocked until replay validation exists |
| Broad scan added | Context and safety violation | Keep fixed input allowlist |

## Related Links

- [[TASK_ROUTING]]
- [[RESEARCH_STATE_RULES]]
- [[RESEARCH_STATE]]
- [[NEXT_BEST_RESEARCH_ACTIONS]]
- [[Evidence Maturity Summary]]

## Next Action

Run `hermes_worker.py --task-queue` and review `09_OPERATOR/NEXT_OPERATOR_ACTION.md`.

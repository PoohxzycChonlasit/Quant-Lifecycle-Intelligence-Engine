# Replay Collection Planner

## Purpose

Define the Phase 12 Hermes Replay Collection Planner v1.

The planner turns replay evidence requirements into operator-reviewed command plans without running replay jobs.

## Scope

- Research planning only.
- Operator review queue only.
- No replay execution.
- No runtime behavior changes.
- No source-project edits.
- No model calls.
- No broad drive scan.

## Inputs

- `obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_MAP.md`
- `obsidian_quant_research_os/04_REPLAY/WEAK_SIGNAL_REPLAY_REQUIREMENTS.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`

## Outputs

- `obsidian_quant_research_os/04_REPLAY/REPLAY_COMMAND_PLAN.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_COLLECTION_CHECKLIST.md`
- `obsidian_quant_research_os/09_OPERATOR/NEXT_REPLAY_ACTION.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_REVIEW_QUEUE.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Plan Fields

- `plan_id`
- `weak_signal_id`
- `related_entity`
- `objective`
- `candidate_command`
- `command_confidence`
- `expected_output`
- `evidence_quality_target`
- `risk_level`
- `review_status`
- `blockers`
- `next_operator_action`

## CLI

```powershell
python hermes_worker.py --replay-plan
python hermes_worker.py --next-replay-action
```

These commands generate plans only. They do not run replay jobs or source-project commands.

## Rules

- Commands are advisory plans only.
- Every plan starts as `REVIEW_REQUIRED` unless there is explicit safe certainty.
- If command syntax is uncertain, mark `NEEDS_OPERATOR_REVIEW`.
- Do not generate live trading, paper runtime, wallet, strategy mutation, risk, or execution commands.
- Do not modify source-project tools or replay logic.
- Do not treat a command plan as evidence.
- Evidence quality requires source report names, selected input files, tool name, run/session identifier, and a review note.

## Failure Modes

| Failure | Result | Mitigation |
|---|---|---|
| Review-required plan is executed directly | Boundary violation | Keep review status explicit |
| Tool arguments are guessed | Bad evidence or runtime risk | Mark uncertain commands `NEEDS_OPERATOR_REVIEW` |
| Planner creates live/paper runtime command | Runtime authority leak | Block prohibited command tokens |
| Plan output is promoted as evidence | False validation | Require replay output and operator evidence review |

## Related Links

- [[REPLAY_COMMAND_PLAN]]
- [[REPLAY_COLLECTION_CHECKLIST]]
- [[NEXT_REPLAY_ACTION]]
- [[REPLAY_PLAN_REVIEW_QUEUE]]
- [[RUNTIME_BOUNDARIES]]

## Next Action

Run `hermes_worker.py --replay-plan` and review `09_OPERATOR/NEXT_REPLAY_ACTION.md`.

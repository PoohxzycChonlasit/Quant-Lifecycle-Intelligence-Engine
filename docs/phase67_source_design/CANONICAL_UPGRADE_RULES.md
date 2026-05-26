# Canonical Upgrade Rules

## Upgrade Rules

| from_level | to_level | required_upgrade | prohibited_shortcut | operator_action |
|---|---|---|---|---|
| PROXY | PARTIAL | Add source lineage and session/lifecycle fields. | Treating `condition_id, asset, side` as canonical. | Review source lineage design. |
| PARTIAL | CANONICAL | Add `run_id`, `paper_trade_replay_key`, stable source lineage, and accepted source path. | Using advisory docs as runtime truth. | Approve read-only source criteria before any future probe. |
| CANONICAL | EXECUTABLE | Add executable PnL authority and runtime truth authority. | Auto-unlock or executable approval from path truth alone. | Require separate executable review. |
| BLOCKED | REVIEWABLE | Resolve missing source criteria without runtime reads in this phase. | Running replay, bot, or runtime inspection. | Keep blocker active until future approval. |

## Blocking Reasons

| blocker | blocking_reason | required_upgrade |
|---|---|---|
| PATH_JOIN_0_77 | No accepted canonical join path. | Define source path, `run_id`, `paper_trade_replay_key`, and lineage requirements. |
| EXECUTABLE_PNL_BLOCKED | No executable PnL authority. | Define executable PnL source criteria in a future read-only design phase. |
| RUNTIME_TRUTH_UNKNOWN | Runtime truth source authority unknown. | Define runtime truth source criteria before any probe. |
| MOS_UNKNOWN | MOS source requirements unknown. | Define MOS source criteria and acceptance thresholds. |

## Expected Unlock Path

1. Keep `PATH_JOIN_0_77` blocked.
2. Define canonical source criteria.
3. Define future read-only probe approval gate.
4. Collect evidence only after operator approval.
5. Review evidence without auto-unlock or truth promotion.

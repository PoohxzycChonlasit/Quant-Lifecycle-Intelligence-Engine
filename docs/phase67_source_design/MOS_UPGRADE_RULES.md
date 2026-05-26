# MOS Upgrade Rules

## Upgrade Criteria

| from_state | to_state | required_upgrade | prohibited_shortcut | operator_action |
|---|---|---|---|---|
| UNKNOWN | SIGNAL_CONTEXT | Add signal identity fields and source document lineage. | Inferring size from signal behavior. | Use only as context. |
| SIGNAL_CONTEXT | PATH_CONTEXT | Add canonical path truth, `paper_trade_replay_key`, and lineage. | Treating paper path as executable size authority. | Keep path blocker active. |
| PATH_CONTEXT | RUNTIME_CONTEXT | Add runtime truth source authority and fill/cancel/partial-fill lineage. | Reading runtime logs without approval. | Keep runtime truth unknown. |
| RUNTIME_CONTEXT | MOS_REVIEWABLE | Add minimum size, threshold, fill-size, partial-fill, and executable cost authority. | Assuming executable thresholds without source lineage. | Require operator review. |
| MOS_REVIEWABLE | EXECUTABLE_REVIEW_INPUT | Add executable PnL authority and preserve audit lineage. | Auto-approval or truth promotion. | No executable approval in PH67G. |

## Unlock Requirements

MOS cannot unlock until:

- Canonical path truth is reached.
- Runtime truth authority is reached.
- Executable PnL authority is reached.
- Minimum executable size authority is source-backed.
- Threshold, fill-size, partial-fill, and cost authority are source-backed.
- Operator review accepts the evidence hierarchy.

## Current Block

`MOS_UNKNOWN` remains active because MOS source lineage, runtime truth authority, path truth authority, and executable PnL authority are not reached.

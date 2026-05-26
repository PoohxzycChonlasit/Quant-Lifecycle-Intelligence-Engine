# MOS Requirements

## Signal Requirements

- `signal_id`
- `condition_id`
- `asset`
- `side`
- `source_doc`

## Path Requirements

- canonical path truth
- `paper_trade_replay_key`
- lineage

## MOS Requirements

- executable minimum size authority
- executable threshold authority
- fill-size authority
- partial-fill authority
- executable cost authority

## Blocked Requirements

- `MOS_UNKNOWN`
- `EXECUTABLE_PNL_BLOCKED`
- `PATH_JOIN_0_77`
- `RUNTIME_TRUTH_UNKNOWN`

## Authority Dependencies

| dependency | current_state | required_before_mos_review |
|---|---|---|
| executable minimum size authority | UNKNOWN | Operator-defined size threshold with source lineage |
| executable threshold authority | UNKNOWN | Threshold source and acceptance rule |
| fill-size authority | UNKNOWN | Source-backed fill size lineage |
| partial-fill authority | UNKNOWN | Source-backed partial fill and remaining size lineage |
| executable cost authority | UNKNOWN | Source-backed cost/slippage/fee or cost model lineage |
| path truth dependency | BLOCKED | Canonical path truth must be reached |
| runtime truth dependency | UNKNOWN | Runtime truth authority must be defined |

## Current State

- MOS authority: `NOT_REACHED`
- MOS state: `UNKNOWN`

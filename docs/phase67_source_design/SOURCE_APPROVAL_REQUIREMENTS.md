# Source Approval Requirements

## Requirement Ladder

| gate | minimum_requirements | cannot_start_until | approval_artifact |
|---|---|---|---|
| PATH_GATE | canonical path source criteria, `run_id`, `paper_trade_replay_key`, lineage, join keys | source path and lineage criteria exist | path source approval note |
| RUNTIME_GATE | runtime source authority, quote/fill/cancel/partial-fill lineage | PATH_GATE accepted | runtime source approval note |
| MOS_GATE | minimum executable size authority, threshold authority, fill-size, partial-fill, cost authority | RUNTIME_GATE accepted | MOS source approval note |
| EXECUTABLE_GATE | executable PnL source authority, runtime truth, MOS authority, path truth | MOS_GATE accepted | executable source approval note |

## Blocked Requirements

- `PATH_JOIN_0_77`
- `RUNTIME_TRUTH_UNKNOWN`
- `MOS_UNKNOWN`
- `EXECUTABLE_PNL_BLOCKED`

## Operator Requirements

Every gate requires:

- source lineage,
- confidence class,
- joinability statement,
- canonical status,
- blocked-state review,
- explicit operator approval,
- no auto-unlock clause.

## Current Status

- PATH_GATE: `BLOCKED`
- RUNTIME_GATE: `BLOCKED`
- MOS_GATE: `BLOCKED`
- EXECUTABLE_GATE: `BLOCKED`
- approval_readiness: `BLOCKED`

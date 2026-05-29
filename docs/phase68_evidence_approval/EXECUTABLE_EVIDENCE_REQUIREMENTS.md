# Executable Evidence Requirements

## Requirement Stack

| evidence_class | required_evidence | authority_required | blocked_by |
|---|---|---|---|
| PATH_EVIDENCE | canonical path truth, `run_id`, `paper_trade_replay_key`, source lineage | path authority | `PATH_JOIN_0_77` |
| RUNTIME_EVIDENCE | quote truth, fill truth, cancel truth, partial-fill truth, runtime lineage | runtime authority | `RUNTIME_TRUTH_UNKNOWN` |
| MOS_EVIDENCE | minimum executable size, threshold, fill-size, partial-fill, cost authority | MOS authority | `MOS_UNKNOWN` |
| EXECUTABLE_PNL_EVIDENCE | executable PnL source, path truth, runtime truth, MOS authority | executable PnL authority | `EXECUTABLE_PNL_BLOCKED` |

## Operator Requirements

Each evidence class requires:

- source lineage,
- confidence classification,
- joinability statement,
- canonical status,
- blocked-state review,
- explicit operator review,
- no truth-promotion clause,
- no executable-approval clause.

## Current Blocked States

- `PATH_JOIN_0_77`
- `RUNTIME_TRUTH_UNKNOWN`
- `MOS_UNKNOWN`
- `EXECUTABLE_PNL_BLOCKED`

## Current Readiness

- approval_readiness: `BLOCKED`
- truth_state: `LOCKED`

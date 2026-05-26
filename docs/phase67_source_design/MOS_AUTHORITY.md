# MOS Authority

## Scope

PH67G defines MOS authority requirements for minimum executable size and executable threshold authority. This is docs-only design. It does not read runtime logs, inspect runtime data, run replay, touch runtime code, create probes, approve execution, promote truth, or infer executable size from assumptions.

## Current Blocker Chain

- `EXECUTABLE_PNL_BLOCKED`
- `PATH_JOIN_0_77`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`

## MOS Authority Definition

MOS authority is the governed evidence authority that defines whether a signal, paper path, or runtime-observed event has enough executable size and cost realism to be reviewed as executable evidence.

MOS authority is not reached until all MOS requirements have source lineage, path truth dependency, runtime truth dependency, and operator acceptance.

## Evidence Hierarchy

| level | authority | required_fields | source_lineage | blocking_reason | operator_action |
|---|---|---|---|---|---|
| SIGNAL_MOS | Advisory size context only | `signal_id`, `condition_id`, `asset`, `side`, `source_doc` | Source document | Cannot define executable minimum size | Use as context only |
| PATH_MOS | Path review input only | SIGNAL fields, canonical path truth, `paper_trade_replay_key`, lineage | Path source lineage | Path truth is blocked | Keep `PATH_JOIN_0_77` blocked |
| RUNTIME_MOS | Runtime review input only | PATH fields, runtime truth source, quote/fill/cancel/partial-fill lineage | Runtime source lineage | Runtime truth is unknown | Keep `RUNTIME_TRUTH_UNKNOWN` active |
| EXECUTABLE_MOS | Potential executable review input only | Runtime MOS plus minimum size, threshold, fill size, partial-fill, cost authority | Runtime and executable PnL lineage | Executable PnL is blocked | No executable approval |

## Required Outputs

- `top_mos_gap`: `MOS_UNKNOWN`
- `mos_authority`: `NOT_REACHED`
- `MOS state`: `UNKNOWN`

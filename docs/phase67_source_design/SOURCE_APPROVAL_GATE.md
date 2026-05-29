# Source Approval Gate

## Scope

PH67I defines source approval gates before PH68. This is docs-only design and does not authorize runtime reads, replay, bot operation, executable approval, truth promotion, or blocker unlock.

## Gate Stack

```text
PATH_GATE
-> RUNTIME_GATE
-> MOS_GATE
-> EXECUTABLE_GATE
```

## Gate Matrix

| gate_type | required_evidence | authority_level | blocked_states | approval_criteria | operator_requirement | unlock_dependency | review_state |
|---|---|---|---|---|---|---|---|
| PATH_GATE | canonical path truth, `run_id`, `paper_trade_replay_key`, source lineage | path truth authority | `PATH_JOIN_0_77` | accepted canonical join path and lineage | operator approval required | none; root gate | BLOCKED |
| RUNTIME_GATE | quote truth, fill truth, cancel truth, partial-fill truth, runtime source lineage | runtime truth authority | `RUNTIME_TRUTH_UNKNOWN` | approved read-only runtime source authority after path gate | operator approval required | PATH_GATE | BLOCKED |
| MOS_GATE | minimum executable size, executable threshold, fill-size, partial-fill, cost authority | MOS authority | `MOS_UNKNOWN` | source-backed MOS authority after runtime gate | operator approval required | RUNTIME_GATE | BLOCKED |
| EXECUTABLE_GATE | executable PnL authority, path truth, runtime truth, MOS authority | executable PnL review authority | `EXECUTABLE_PNL_BLOCKED` | executable evidence source authority after MOS gate | operator approval required | MOS_GATE | BLOCKED |

## Outputs

- `gate_count`: `4`
- `blocked_gate_count`: `4`
- `top_gate_blocker`: `PATH_JOIN_0_77`
- `approval_readiness`: `BLOCKED`
- `expected_next_phase`: `PH68 executable evidence source approval planning`
- `executable_truth`: `LOCKED`

## Safety

No gate can approve execution, promote truth, run replay, inspect runtime, or auto-unlock blockers.

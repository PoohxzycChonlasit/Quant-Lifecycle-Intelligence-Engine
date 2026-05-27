# Executable Blocker Dependency Graph

## Scope

PH67H designs the executable blocker dependency graph as read-only documentation. It does not implement runtime behavior, inspect runtime data, run replay, run bots, approve execution, promote truth, or unlock blockers.

## Required Graph

```text
PATH_JOIN_0_77
-> RUNTIME_TRUTH_UNKNOWN
-> MOS_UNKNOWN
-> EXECUTABLE_PNL_BLOCKED
```

## Dependency Table

| blocker | depends_on | blocks | current_state | unlock_condition | evidence_required | operator_action |
|---|---|---|---|---|---|---|
| PATH_JOIN_0_77 | NONE | RUNTIME_TRUTH_UNKNOWN | BLOCKED | Canonical path truth source criteria accepted | `run_id`, `paper_trade_replay_key`, source lineage, canonical join path | Define source criteria; keep blocked |
| RUNTIME_TRUTH_UNKNOWN | PATH_JOIN_0_77 | MOS_UNKNOWN | UNKNOWN | Runtime truth source authority accepted after path truth | quote truth, fill truth, cancel truth, partial-fill truth, runtime lineage | Design read-only runtime truth criteria |
| MOS_UNKNOWN | RUNTIME_TRUTH_UNKNOWN | EXECUTABLE_PNL_BLOCKED | UNKNOWN | MOS authority accepted after runtime truth | executable minimum size, threshold, fill-size, partial-fill, cost authority | Design MOS authority criteria |
| EXECUTABLE_PNL_BLOCKED | MOS_UNKNOWN | EXECUTABLE_TRUTH | BLOCKED | Executable PnL authority accepted after MOS | executable PnL source authority, path truth, runtime truth, MOS authority | Keep executable truth locked |

## Output

- `root_blocker`: `PATH_JOIN_0_77`
- `terminal_blocker`: `EXECUTABLE_PNL_BLOCKED`
- `dependency_depth`: `4`
- `unlock_order`: `PATH_JOIN_0_77 -> RUNTIME_TRUTH_UNKNOWN -> MOS_UNKNOWN -> EXECUTABLE_PNL_BLOCKED`
- `top_unlock_target`: `PATH_JOIN_0_77`
- `expected_next_phase`: `PH67I source approval gate design`
- `executable_truth`: `LOCKED`

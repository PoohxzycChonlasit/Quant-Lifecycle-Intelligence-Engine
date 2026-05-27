# Unlock Sequence Model

## Purpose

Define the required order for future executable truth blocker review. This model is design-only and cannot unlock or approve anything.

## Sequence

| sequence | blocker | required_before_next | next_blocker | state_after_ph67h |
|---|---|---|---|---|
| 1 | PATH_JOIN_0_77 | Canonical path truth source criteria and operator acceptance | RUNTIME_TRUTH_UNKNOWN | BLOCKED |
| 2 | RUNTIME_TRUTH_UNKNOWN | Runtime source authority, quote/fill/cancel/partial-fill lineage | MOS_UNKNOWN | UNKNOWN |
| 3 | MOS_UNKNOWN | Minimum size, threshold, fill-size, partial-fill, cost authority | EXECUTABLE_PNL_BLOCKED | UNKNOWN |
| 4 | EXECUTABLE_PNL_BLOCKED | Executable PnL authority and operator review | EXECUTABLE_TRUTH | BLOCKED |

## Unlock Rules

- Later blockers cannot unlock before earlier blockers.
- Runtime truth cannot unlock before canonical path truth.
- MOS cannot unlock before runtime truth.
- Executable PnL cannot unlock before MOS.
- Executable truth remains locked after all design phases until operator-reviewed evidence exists.

## Output

- `root_blocker`: `PATH_JOIN_0_77`
- `terminal_blocker`: `EXECUTABLE_PNL_BLOCKED`
- `dependency_depth`: `4`
- `unlock_order`: `PATH_JOIN_0_77, RUNTIME_TRUTH_UNKNOWN, MOS_UNKNOWN, EXECUTABLE_PNL_BLOCKED`
- `top_unlock_target`: `PATH_JOIN_0_77`
- `expected_next_phase`: `PH67I`

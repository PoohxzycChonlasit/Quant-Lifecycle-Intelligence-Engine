# Blocker Dependency Rules

## Rule Set

| rule | description |
|---|---|
| ROOT_FIRST | `PATH_JOIN_0_77` must be addressed before runtime truth can become reviewable. |
| RUNTIME_AFTER_PATH | `RUNTIME_TRUTH_UNKNOWN` depends on canonical path truth. |
| MOS_AFTER_RUNTIME | `MOS_UNKNOWN` depends on runtime truth authority. |
| PNL_AFTER_MOS | `EXECUTABLE_PNL_BLOCKED` depends on MOS authority. |
| NO_SKIP | No blocker can be skipped by proxy evidence, signal evidence, or assumptions. |
| OPERATOR_REQUIRED | Every transition requires operator review. |
| NO_AUTO_UNLOCK | No design doc, graph, or source criterion can auto-unlock executable truth. |

## Blocker Rules by Node

| blocker | rule | prohibited_shortcut | operator_action |
|---|---|---|---|
| PATH_JOIN_0_77 | Establish canonical join criteria first | Treating proxy joins as canonical | Define and review canonical path criteria |
| RUNTIME_TRUTH_UNKNOWN | Require path truth before runtime authority | Reading runtime or inferring runtime truth | Define read-only runtime authority criteria |
| MOS_UNKNOWN | Require runtime truth before MOS authority | Inferring executable size or cost from assumptions | Define source-backed MOS criteria |
| EXECUTABLE_PNL_BLOCKED | Require MOS before executable PnL authority | Treating signal/paper/path PnL as executable PnL | Keep executable truth locked |

## Safety Rules

- No code changes.
- No runtime reads.
- No replay execution.
- No bot runs.
- No executable approval.
- No truth promotion.
- No push.

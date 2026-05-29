# Executable Evidence Classes

Phase: PH68B
Status: CLASSIFICATION_ONLY

## Class Definitions

| Class | Includes | Excludes | Current State | Reason |
|---|---|---|---|---|
| SIGNAL | signal findings, paper evidence, research claims, session-edge candidates | runtime truth, fills, executable PnL authority | REVIEWABLE_ADVISORY | signal evidence may support cognition but cannot unlock executable truth |
| PATH | canonical path lineage, join keys, replay key lineage, source chain | runtime fills, MOS authority, executable PnL approval | BLOCKED | `PATH_JOIN_0_77` prevents canonical path truth |
| RUNTIME | runtime quote/fill/cancel/partial-fill truth and runtime lineage | signal-only or proxy claims | BLOCKED | `RUNTIME_TRUTH_UNKNOWN` prevents runtime authority |
| EXECUTABLE | executable PnL, executable realism, executable threshold satisfaction | paper-only PnL, proxy path truth, unapproved runtime truth | BLOCKED | `EXECUTABLE_PNL_BLOCKED` remains terminal blocker |

## Review Order

1. SIGNAL may be reviewed as advisory context.
2. PATH must be approved before runtime authority can be reviewed.
3. RUNTIME must be approved before MOS and executable authority can be reviewed.
4. EXECUTABLE remains blocked until path, runtime, and MOS dependencies are approved for review.

## Blocked Class Summary

| Blocked Class | Blocker | Dependency Position |
|---|---|---|
| PATH | `PATH_JOIN_0_77` | root |
| RUNTIME | `RUNTIME_TRUTH_UNKNOWN` | after PATH |
| EXECUTABLE | `EXECUTABLE_PNL_BLOCKED` | terminal |

MOS remains an approval dependency between RUNTIME and EXECUTABLE, but PH68B classifies MOS as an authority dependency rather than a separate evidence class.

## Outputs

- class_count: `4`
- blocked_classes: `3`
- top_class_blocker: `PATH_JOIN_0_77`
- truth_state: `LOCKED`
- approval_readiness: `BLOCKED`

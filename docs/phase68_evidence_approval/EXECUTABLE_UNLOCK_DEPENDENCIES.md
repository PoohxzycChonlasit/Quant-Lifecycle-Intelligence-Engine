# Executable Unlock Dependencies

Phase: PH68D
Status: DEPENDENCY_MODEL

## Dependency Graph

```text
PATH_JOIN_0_77
  blocks RUNTIME_TRUTH_UNKNOWN
RUNTIME_TRUTH_UNKNOWN
  blocks MOS_UNKNOWN
MOS_UNKNOWN
  blocks EXECUTABLE_PNL_BLOCKED
EXECUTABLE_PNL_BLOCKED
  blocks executable truth readiness
```

## Dependency Table

| Target | Depends On | Blocks | Current State | Authority Requirement | Operator Action |
|---|---|---|---|---|---|
| PATH_JOIN_0_77 | none | RUNTIME_TRUTH_UNKNOWN | BLOCKED | canonical path truth | review path join evidence |
| RUNTIME_TRUTH_UNKNOWN | PATH_JOIN_0_77 | MOS_UNKNOWN | BLOCKED | runtime truth | review runtime source authority |
| MOS_UNKNOWN | RUNTIME_TRUTH_UNKNOWN | EXECUTABLE_PNL_BLOCKED | BLOCKED | MOS authority | review executable threshold evidence |
| EXECUTABLE_PNL_BLOCKED | MOS_UNKNOWN | executable truth readiness | BLOCKED | executable PnL authority | review executable PnL source authority |

## Dependency Rules

- The root unlock target is `PATH_JOIN_0_77`.
- No downstream target may move to READY_FOR_APPROVAL while its parent dependency remains blocked.
- Runtime truth review requires canonical path truth first.
- MOS review requires runtime truth authority first.
- Executable PnL review requires MOS, runtime, and path authority first.
- Unlock planning never grants executable approval.

## Outputs

- unlock_count: `4`
- blocked_unlocks: `4`
- top_unlock_blocker: `PATH_JOIN_0_77`
- truth_state: `LOCKED`
- approval_readiness: `BLOCKED`

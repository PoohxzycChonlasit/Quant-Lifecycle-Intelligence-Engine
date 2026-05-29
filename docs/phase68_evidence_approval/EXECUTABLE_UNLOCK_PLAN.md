# Executable Unlock Plan

Phase: PH68D
Status: READ_ONLY_DESIGN
Truth state: LOCKED
Approval readiness: BLOCKED

## Purpose

This plan defines the advisory unlock sequence for executable evidence. It does not approve evidence, promote truth, read runtime data, run replay, or operate a bot.

## Unlock Chain

```text
PATH_JOIN_0_77
-> RUNTIME_TRUTH_UNKNOWN
-> MOS_UNKNOWN
-> EXECUTABLE_PNL_BLOCKED
```

## Unlock Plan

| Unlock Target | Unlock Criteria | Dependency | Authority Requirement | Review Stage | Operator Action | Blocked State | Upgrade Path |
|---|---|---|---|---|---|---|---|
| PATH_JOIN_0_77 | canonical path join evidence with lineage and approved join keys | none | path truth authority | BLOCKED -> REVIEWING | approve path source review scope | BLOCKED | unlocks runtime truth review |
| RUNTIME_TRUTH_UNKNOWN | approved runtime truth source lineage for quote, fill, cancel, and partial-fill evidence | PATH_JOIN_0_77 | runtime truth authority | BLOCKED -> REVIEWING | approve runtime source review scope | BLOCKED | unlocks MOS review |
| MOS_UNKNOWN | approved minimum executable size, threshold, fill-size, partial-fill, and cost authority | RUNTIME_TRUTH_UNKNOWN | MOS authority | BLOCKED -> REVIEWING | approve MOS evidence review scope | BLOCKED | unlocks executable PnL review |
| EXECUTABLE_PNL_BLOCKED | executable PnL source backed by path, runtime, and MOS authority | MOS_UNKNOWN | executable PnL authority | BLOCKED -> REVIEWING | approve executable evidence review scope only | BLOCKED | may reach READY_FOR_APPROVAL later, not executable approval |

## Current Position

The chain is blocked at `PATH_JOIN_0_77`. Downstream unlock targets remain blocked because runtime truth, MOS authority, and executable PnL authority depend on canonical path truth first.

## Outputs

- `unlock_count`: `4`
- `blocked_unlocks`: `4`
- `top_unlock_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.

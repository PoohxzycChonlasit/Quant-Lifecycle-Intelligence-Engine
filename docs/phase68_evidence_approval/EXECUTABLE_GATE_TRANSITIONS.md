# Executable Gate Transitions

Phase: PH68E
Status: TRANSITION_MODEL

## Allowed Gate Transitions

| From Gate | To Gate | Required Condition | Operator Action |
|---|---|---|---|
| PATH_GATE | RUNTIME_GATE | `PATH_JOIN_0_77` cleared by operator-reviewed path evidence | approve path gate exit for review only |
| RUNTIME_GATE | MOS_GATE | `RUNTIME_TRUTH_UNKNOWN` cleared by operator-reviewed runtime source authority | approve runtime gate exit for review only |
| MOS_GATE | EXECUTABLE_GATE | `MOS_UNKNOWN` cleared by operator-reviewed MOS authority | approve MOS gate exit for review only |
| EXECUTABLE_GATE | READY_FOR_APPROVAL | `EXECUTABLE_PNL_BLOCKED` cleared by operator-reviewed executable PnL evidence | approve review readiness only |
| Any gate | BLOCKED | dependency missing or authority blocker active | keep executable truth locked |

## Forbidden Gate Transitions

| From | To | Reason |
|---|---|---|
| PATH_GATE | MOS_GATE | skips runtime truth authority |
| PATH_GATE | EXECUTABLE_GATE | skips runtime and MOS authority |
| RUNTIME_GATE | EXECUTABLE_GATE | skips MOS authority |
| MOS_GATE | APPROVED | skips executable PnL gate |
| EXECUTABLE_GATE | executable truth | truth promotion is forbidden |
| BLOCKED | executable approval | active blockers prevent approval |

## Current Transition State

The current transition is blocked at PATH_GATE. `PATH_JOIN_0_77` must be addressed before any downstream gate can move.

## Outputs

- `gate_count`: `4`
- `blocked_gate_count`: `4`
- `top_gate_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

No automatic gate transitions. No executable approval. No truth promotion.

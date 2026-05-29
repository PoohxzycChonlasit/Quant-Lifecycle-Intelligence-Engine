# Executable Review Stages

Phase: PH68C
Status: STAGE_MODEL

## Stage Definitions

| Stage | Review Meaning | Authority Requirement | Operator Action |
|---|---|---|---|
| DISCOVERED | a candidate evidence source or blocker is known | source identity and advisory lineage | acknowledge discovery without approval |
| COLLECTING | required fields and source scope are being defined | field-level collection scope | approve safe collection scope only |
| PARTIAL | evidence exists but is incomplete or non-canonical | partial evidence authority | require more evidence or identify blockers |
| REVIEWING | operator can inspect evidence state and blockers | operator review authority | decide whether evidence remains blocked |
| READY_FOR_APPROVAL | every dependency is ready for approval review | path, runtime, MOS, and executable PnL authority | approve review readiness only |
| APPROVED | evidence has been approved for review workflow | approved-for-review authority | preserve advisory record, no truth promotion |
| BLOCKED | evidence cannot progress due to active blockers | blocked authority | keep executable truth locked |

## Current State

| Field | Value |
|---|---|
| current_stage | BLOCKED |
| top_stage_blocker | `PATH_JOIN_0_77` |
| truth_state | LOCKED |
| approval_readiness | BLOCKED |

## Stage Dependencies

| Stage | Dependency |
|---|---|
| DISCOVERED | none |
| COLLECTING | DISCOVERED |
| PARTIAL | COLLECTING |
| REVIEWING | PARTIAL |
| READY_FOR_APPROVAL | REVIEWING and all authority blockers cleared |
| APPROVED | READY_FOR_APPROVAL and operator approval |
| BLOCKED | any unresolved authority blocker |

## Outputs

- stage_count: `7`
- blocked_stage_count: `1`
- top_stage_blocker: `PATH_JOIN_0_77`
- truth_state: `LOCKED`
- approval_readiness: `BLOCKED`

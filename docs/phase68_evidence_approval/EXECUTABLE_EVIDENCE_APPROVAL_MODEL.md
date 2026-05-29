# Executable Evidence Approval Model

## Scope

PH68A designs executable evidence approval planning only. It does not read runtime, run replay, run bots, approve execution, promote truth, or unlock blockers.

## Evidence Classes

| evidence_class | approval_level | blocked_state | operator_requirement | unlock_dependency | review_state |
|---|---|---|---|---|---|
| PATH_EVIDENCE | PATH_APPROVAL_REQUIRED | `PATH_JOIN_0_77` | operator must approve canonical path evidence | none; root dependency | BLOCKED |
| RUNTIME_EVIDENCE | RUNTIME_APPROVAL_REQUIRED | `RUNTIME_TRUTH_UNKNOWN` | operator must approve runtime truth evidence source | PATH_EVIDENCE | BLOCKED |
| MOS_EVIDENCE | MOS_APPROVAL_REQUIRED | `MOS_UNKNOWN` | operator must approve minimum executable size and threshold evidence | RUNTIME_EVIDENCE | BLOCKED |
| EXECUTABLE_PNL_EVIDENCE | EXECUTABLE_APPROVAL_REQUIRED | `EXECUTABLE_PNL_BLOCKED` | operator must approve executable PnL evidence source | MOS_EVIDENCE | BLOCKED |

## Outputs

- `evidence_class_count`: `4`
- `blocked_evidence_count`: `4`
- `top_evidence_blocker`: `PATH_JOIN_0_77`
- `approval_readiness`: `BLOCKED`
- `truth_state`: `LOCKED`

## Safety

Approval planning is advisory only. It cannot approve execution, promote truth, read runtime, execute replay, run bots, or unlock blockers.

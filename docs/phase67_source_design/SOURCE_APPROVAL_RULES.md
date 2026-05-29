# Source Approval Rules

## Gate Rules

| rule | description |
|---|---|
| ORDERED_GATES | Gates must be reviewed in dependency order: PATH -> RUNTIME -> MOS -> EXECUTABLE. |
| ROOT_BLOCKER_FIRST | `PATH_JOIN_0_77` blocks all downstream source approval. |
| NO_PROXY_APPROVAL | Proxy evidence cannot approve source authority. |
| NO_AUTO_UNLOCK | Gate approval cannot automatically unlock blockers. |
| OPERATOR_REQUIRED | Every gate requires explicit operator review. |
| NO_RUNTIME_IN_PH67I | No runtime reads or runtime mutation are authorized. |
| NO_EXECUTABLE_APPROVAL | Source approval design is not executable approval. |
| NO_TRUTH_PROMOTION | Source approval design cannot promote truth. |

## Unlock Dependency Rules

| dependency | rule |
|---|---|
| RUNTIME_GATE depends on PATH_GATE | Runtime truth cannot be approved before canonical path truth. |
| MOS_GATE depends on RUNTIME_GATE | MOS authority cannot be approved before runtime truth. |
| EXECUTABLE_GATE depends on MOS_GATE | Executable PnL source authority cannot be approved before MOS. |
| executable truth depends on EXECUTABLE_GATE | Executable truth remains locked even if a future gate becomes reviewable. |

## Stop Conditions

Stop approval review if:

- path truth is not canonical,
- runtime source authority is unknown,
- MOS authority is unknown,
- executable PnL authority is blocked,
- source lineage is missing,
- operator approval is absent,
- runtime read/replay/bot action would be required.

## Safety

Advisory only. No source approval is executed by this design document.

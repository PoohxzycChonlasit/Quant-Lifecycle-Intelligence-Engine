# Executable Unlock Rules

Phase: PH68D
Status: RULE_MODEL

## Rules

| Rule | Requirement | Safety Effect |
|---|---|---|
| Root-first unlock | `PATH_JOIN_0_77` must be addressed before downstream review | prevents proxy path truth from unlocking runtime truth |
| Runtime-after-path | runtime truth cannot review before canonical path truth | preserves source lineage |
| MOS-after-runtime | MOS authority cannot review before runtime truth authority | prevents assumed executable thresholds |
| PnL-after-MOS | executable PnL cannot review before MOS authority | prevents premature executable PnL claims |
| Operator-required | every unlock movement requires operator review | prevents auto unlock |
| Advisory-only | unlock planning is not executable approval | prevents truth promotion |

## Blocked Conditions

| Blocker | Blocked Condition | Required Clearance |
|---|---|---|
| PATH_JOIN_0_77 | canonical path truth not established | operator-approved path evidence review |
| RUNTIME_TRUTH_UNKNOWN | runtime truth authority unknown | operator-approved runtime evidence review |
| MOS_UNKNOWN | minimum executable size authority unknown | operator-approved MOS evidence review |
| EXECUTABLE_PNL_BLOCKED | executable PnL authority blocked | operator-approved executable PnL review readiness |

## Upgrade Restrictions

- BLOCKED may move only to REVIEWING after operator-approved evidence scope exists.
- REVIEWING may move to READY_FOR_APPROVAL only after all dependencies are cleared.
- READY_FOR_APPROVAL is review readiness only, not executable approval.
- APPROVED evidence review never promotes executable truth.

## Outputs

- `unlock_count`: `4`
- `blocked_unlocks`: `4`
- `top_unlock_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

No runtime reads. No replay. No bot. No executable approval. No truth promotion.

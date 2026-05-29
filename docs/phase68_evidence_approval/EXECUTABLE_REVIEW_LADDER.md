# Executable Review Ladder

Phase: PH68C
Status: READ_ONLY_DESIGN
Truth state: LOCKED
Approval readiness: BLOCKED

## Purpose

This ladder defines advisory review stages for executable evidence. It does not approve evidence, promote truth, read runtime data, run replay, or operate a bot.

## Ladder

| Stage | Entry Criteria | Exit Criteria | Blocked Conditions | Authority Requirement | Operator Action | Dependency | Upgrade Path |
|---|---|---|---|---|---|---|---|
| DISCOVERED | evidence source or blocker is identified | source is scoped for collection | missing source lineage | advisory source identification | record source as advisory only | none | COLLECTING |
| COLLECTING | source scope and required fields are known | minimum evidence fields are available | collection source blocked or forbidden | evidence field scope | approve collection scope only | DISCOVERED | PARTIAL |
| PARTIAL | some fields exist, but authority is incomplete | authority requirements are satisfied for review | partial lineage, proxy joins, missing runtime authority | partial evidence authority | decide whether more evidence is required | COLLECTING | REVIEWING |
| REVIEWING | operator has enough evidence to inspect | review decision identifies readiness or blocker | unresolved path, runtime, MOS, or PnL blocker | operator review authority | review without approving executable truth | PARTIAL | READY_FOR_APPROVAL or BLOCKED |
| READY_FOR_APPROVAL | all required authority dependencies are review-ready | operator approves for evidence review workflow | any blocker remains active | path, runtime, MOS, and executable PnL authority | approve review readiness only | REVIEWING | APPROVED |
| APPROVED | operator-approved evidence review state exists | no automatic truth promotion allowed | executable truth still requires separate governance | approved-for-review authority | preserve advisory approval record | READY_FOR_APPROVAL | no auto upgrade |
| BLOCKED | root or dependent authority is blocked | blocker resolved by operator-approved evidence | `PATH_JOIN_0_77`, `RUNTIME_TRUTH_UNKNOWN`, `MOS_UNKNOWN`, `EXECUTABLE_PNL_BLOCKED` | blocked authority | keep executable truth locked | any blocked stage | return to prior eligible stage after blocker clearance |

## Current Ladder Position

The current ladder position is `BLOCKED` because the root dependency `PATH_JOIN_0_77` prevents canonical path truth. Later stages exist only as review design and cannot be reached while approval readiness is blocked.

## Outputs

- `stage_count`: `7`
- `blocked_stage_count`: `1`
- `top_stage_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.

# Executable Review Transitions

Phase: PH68C
Status: TRANSITION_MODEL

## Allowed Transitions

| From | To | Required Condition | Operator Requirement |
|---|---|---|---|
| DISCOVERED | COLLECTING | source scope is defined | operator accepts collection scope |
| COLLECTING | PARTIAL | minimum non-authoritative fields exist | operator marks evidence partial |
| PARTIAL | REVIEWING | enough evidence exists for blocker review | operator starts review |
| REVIEWING | READY_FOR_APPROVAL | all blockers cleared by approved evidence | operator confirms readiness |
| READY_FOR_APPROVAL | APPROVED | approval review is completed | operator approves evidence review only |
| Any stage | BLOCKED | blocker is active or dependency is missing | operator keeps evidence blocked |
| BLOCKED | DISCOVERED | blocker source is re-scoped from scratch | operator restarts advisory discovery |
| BLOCKED | COLLECTING | blocker is scoped and safe collection is allowed | operator approves collection scope |
| BLOCKED | PARTIAL | partial evidence exists after blocker reduction | operator confirms partial state |
| BLOCKED | REVIEWING | blocker evidence is sufficient for review but not approval | operator starts blocker review |

## Forbidden Transitions

| From | To | Reason |
|---|---|---|
| DISCOVERED | APPROVED | bypasses collection, authority, and review |
| COLLECTING | READY_FOR_APPROVAL | bypasses partial and review states |
| PARTIAL | APPROVED | bypasses operator readiness |
| REVIEWING | APPROVED | bypasses READY_FOR_APPROVAL |
| BLOCKED | APPROVED | active blocker prevents approval |
| APPROVED | executable truth | truth promotion is outside this ladder and remains forbidden |

## Current Blocked Transition

The active transition pressure is from `BLOCKED` toward `COLLECTING` or `REVIEWING`, but it cannot progress until `PATH_JOIN_0_77` is addressed by operator-approved source evidence.

## Outputs

- `stage_count`: `7`
- `blocked_stage_count`: `1`
- `top_stage_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

No automatic transitions. No executable approval. No truth promotion.

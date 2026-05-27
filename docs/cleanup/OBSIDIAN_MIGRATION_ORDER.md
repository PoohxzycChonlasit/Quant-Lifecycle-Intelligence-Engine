# Obsidian Migration Order

## Purpose

Define the future migration order if operator later approves movement. This document does not authorize movement.

## Ordered Plan

| order | batch | action | readiness |
|---:|---|---|---|
| 1 | batch_1_safe | keep topology skeletons and dashboard placeholders additive | ready as skeleton only |
| 2 | batch_2_review | prepare phase-freeze, frontier, runtime mapping manifests | not ready |
| 3 | batch_3_archive | build archive eligibility registry and dashboard coverage | not ready |
| 4 | batch_4_high_risk | run link inventory for external/archive/decision memory | not ready |
| 5 | batch_5_blocked | defer active review, executable, contradiction, master/dashboard movement | blocked |

## Required Before Any Move

1. Clean checkpoint commit.
2. Exact move manifest.
3. Link inventory.
4. Old path -> new path map.
5. Dashboard relink plan.
6. Index recovery plan.
7. Rollback plan.
8. Operator approval.

## Do Not Move Until Last

- `82_SESSION_EDGE_REVIEW`
- `76_CONTRADICTION_MEMORY`
- executable PH86-PH96 folders
- `90_MASTER_INDEX`
- `00_DASHBOARD`
- dashboard phase folders

## Final Stop Conditions

Stop if:

- migration readiness remains `NOT_READY`,
- active review would be affected,
- executable blocker state would be affected,
- master/dashboard link validation is unavailable,
- archive registry semantics are unclear,
- operator approval is missing,
- rollback plan is incomplete.

## Safety

No migration, relink, move, archive, runtime, replay, or push is authorized.

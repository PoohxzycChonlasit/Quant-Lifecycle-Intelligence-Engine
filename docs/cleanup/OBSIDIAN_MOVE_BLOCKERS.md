# Obsidian Move Blockers

## Scope

Registry of blockers that prevent folder migration. Planning only.

## Blocked Groups

| group | blocker | class | required_to_clear |
|---|---|---|---|
| `82_SESSION_EDGE_REVIEW` | Active SESSION_EDGE review for `CM-20260525-CA5703` | ACTIVE_REVIEW | Operator closes or explicitly approves moving active review with redirect plan. |
| `76_CONTRADICTION_MEMORY` | Active contradiction memory state | ACTIVE_REVIEW | Contradiction state audit and operator approval. |
| executable PH86-PH96 | Executable blocker/authority state | MOVE_BLOCKED | Executable dashboard, blocker audit, and operator approval. |
| `90_MASTER_INDEX` | Central navigation dependency | MOVE_BLOCKED | Full dashboard hub and relink plan. |
| `00_DASHBOARD` | Operator entry point | MOVE_BLOCKED | Operator approval and dashboard hub. |
| dashboard phase folders | Existing policy/model surfaces | MOVE_BLOCKED | Dashboard topology activation and relink plan. |
| `69_COMPRESSION_EXECUTOR` | Archive exclusion/active-metric semantics | HIGH_LINK_RISK | Archive eligibility registry and metric exclusion verification. |
| `50_EXTERNAL_RESEARCH` | Very high reference pressure | HIGH_LINK_RISK | Source dashboard and link inventory. |
| `57_DECISION_MEMORY` | Graph/index dependencies | HIGH_LINK_RISK | Memory dashboard and decision graph link audit. |

## Link Pressure Blockers

| term | approximate referencing files | implication |
|---|---:|---|
| `50_EXTERNAL_RESEARCH` | 463 | Do not move before source link inventory. |
| `EXECUTABLE` | 68 | Executable domain has broad references. |
| `SESSION_EDGE` | 55 | Active review references are widespread. |
| `CM-20260525-CA5703` | 34 | Active contradiction ID must remain stable. |
| `57_DECISION_MEMORY` | 31 | Decision graph links need audit. |
| `90_MASTER_INDEX` | 28 | Master index movement affects navigation. |
| `00_DASHBOARD` | 28 | Dashboard movement affects operator entry. |

## Operator Requirements

No blocked group can move without:

- exact move manifest,
- link impact report,
- dashboard coverage,
- rollback plan,
- operator approval,
- clean checkpoint commit.

## Safety

This document authorizes no movement.

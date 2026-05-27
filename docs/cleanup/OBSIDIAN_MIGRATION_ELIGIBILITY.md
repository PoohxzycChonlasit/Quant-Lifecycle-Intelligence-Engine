# Obsidian Migration Eligibility

## Scope

Read-only migration eligibility registry. No migration, relink, move, archive, delete, or runtime action is authorized.

## Status Classes

- `MOVE_ALLOWED`: Eligible only for future approved migration; no action now.
- `MOVE_LATER`: Candidate after prerequisites.
- `MOVE_BLOCKED`: Not eligible until blocker conditions clear.
- `ACTIVE_REVIEW`: Active review state; do not move.
- `HIGH_LINK_RISK`: Requires link inventory, dashboard coverage, and operator approval.

## Eligibility Registry

| folder / group | status | reason | risk | link_pressure | move_order | operator_requirement |
|---|---|---|---|---|---|---|
| topology skeleton folders | MOVE_ALLOWED | Empty/additive future folders already exist. | low | low | 0 | approve future population policy |
| root checkpoint notes | MOVE_LATER | Phase-freeze target exists, but needs manifest. | medium | low-medium | 2 | approve phase-freeze manifest |
| root handoff notes | MOVE_LATER | Handoff target exists, but needs manifest. | medium | low-medium | 2 | approve handoff manifest |
| `53_EMERGENT_FRONTIERS` | MOVE_LATER | Indexed, low density, but needs frontier dashboard. | medium | medium | 4 | approve frontier dashboard |
| `05_ACTIVE_FRONTIERS` | MOVE_LATER | Active frontier semantics. | medium | medium | 4 | approve frontier dashboard |
| `19_FRONTIER_PRESSURE` | MOVE_LATER | Pressure state may be operational. | medium | medium | 4 | approve frontier dashboard |
| `50_EXTERNAL_RESEARCH` | HIGH_LINK_RISK | Very high note count and reference pressure. | high | very high | 6 | source dashboard, link inventory, operator approval |
| `69_COMPRESSION_EXECUTOR` | HIGH_LINK_RISK | Archive/isolation semantics affect active metrics. | high | high | 6 | archive dashboard, registry check, operator approval |
| `57_DECISION_MEMORY` | HIGH_LINK_RISK | High density and graph/index dependencies. | high | high | 7 | memory dashboard and graph link audit |
| `76_CONTRADICTION_MEMORY` | ACTIVE_REVIEW | Contains active reviewing contradiction. | very high | high | last | resolve/review state and operator approval |
| `82_SESSION_EDGE_REVIEW` | ACTIVE_REVIEW | Active `CM-20260525-CA5703` review artifacts. | very high | very high | last | review closure or explicit operator exception |
| `78_CONTRADICTION_REVIEW_QUEUE` | MOVE_BLOCKED | Coupled to contradiction memory. | high | medium | last | contradiction dashboard and queue review |
| `86-96 executable folders` | MOVE_BLOCKED | Executable truth/blocker state is authority-sensitive. | high | high | last | executable dashboard, blocker audit, operator approval |
| `90_MASTER_INDEX` | MOVE_BLOCKED | Central navigation surface. | very high | high | last | dashboard hub and full relink plan |
| `00_DASHBOARD` | MOVE_BLOCKED | Operator entry surface. | very high | high | last | dashboard hub and operator approval |
| `80/85/90/95 dashboard folders` | MOVE_BLOCKED | Existing dashboard policy/model surfaces. | high | high | after hub | dashboard relink plan |
| `docs/phase64_runtime_mapping` | MOVE_LATER | Outside vault, source authority docs. | medium | medium | 5 | runtime mapping dashboard |
| `docs/phase67_source_design` | MOVE_LATER | Outside vault, source authority docs. | medium | medium | 5 | runtime mapping dashboard |

## Migration Readiness

Overall readiness: `NOT_READY`.

Reason:

- active review folders remain open,
- high-link folders need link inventory,
- dashboard hub is placeholder only,
- archive eligibility registry is not executable,
- no operator-approved move manifest exists.

## Expected Migration Batches

1. Additive topology/dashboard policy only.
2. Phase-freeze checkpoint/handoff after manifest.
3. Low-density frontier folders after frontier dashboard.
4. Runtime mapping docs after dashboard policy.
5. External/archive high-volume folders after registry and link audit.
6. Memory folders after memory dashboard.
7. Active review/executable/contradiction/master/dashboard folders last.

## Safety

No moves, relinks, archive actions, runtime access, replay, or push.

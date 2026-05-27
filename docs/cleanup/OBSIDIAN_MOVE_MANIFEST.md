# Obsidian Move Manifest

## Scope

Planning-only migration manifest. No moves, relinks, archive actions, runtime access, replay, or push are authorized.

## Manifest By Future Group

| future group | candidate folders | move eligibility | risk | link pressure | batch | blocked status | operator requirement |
|---|---|---|---|---|---|---|---|
| `memory/` | `23_COGNITION_MEMORY`, `57_DECISION_MEMORY`, `60_MEMORY_DECAY`, `72_MEMORY_DEBT`, `76_CONTRADICTION_MEMORY` | MOVE_LATER / ACTIVE_REVIEW | high | high | batch_4_high_risk / batch_5_blocked | blocked by active contradiction memory and decision graph risk | memory dashboard, graph audit, operator approval |
| `governance/` | `11_EVIDENCE_PROMOTION`, `66_GOVERNANCE_CONSOLIDATION`, `67_INGESTION_GOVERNANCE`, `81_CONTRADICTION_GOVERNANCE_ROUTER`, `87_EXECUTABLE_APPROVAL_GATE` | MOVE_LATER / MOVE_BLOCKED | medium-high | medium | batch_2_review / batch_5_blocked | blocked where tied to executable/contradiction authority | governance dashboard, operator approval |
| `review/` | `09_OPERATOR`, `78_CONTRADICTION_REVIEW_QUEUE`, `82_SESSION_EDGE_REVIEW`, `91_EXECUTABLE_OPERATOR_REVIEW` | ACTIVE_REVIEW / MOVE_BLOCKED | very high | high | batch_5_blocked | active review and operator queue risk | review closure or explicit exception |
| `executables/` | `01_EXECUTABLE_TRUTH`, `86_EXECUTABLE_REVIEW_QUEUE`, `87_EXECUTABLE_APPROVAL_GATE`, `88_EXECUTABLE_BLOCKERS`, `89_EXECUTABLE_UNLOCK`, `90_EXECUTABLE_DASHBOARD`, `91_EXECUTABLE_OPERATOR_REVIEW`, `92-96 executable farming folders` | MOVE_BLOCKED | high | high | batch_5_blocked | executable truth and blocker state | executable dashboard, blocker audit, operator approval |
| `session_edge/` | `82_SESSION_EDGE_REVIEW`, `83_SESSION_EDGE_EVIDENCE_COLLECTOR`, `84_SESSION_EDGE_INTAKE`, `85_SESSION_EDGE_DASHBOARD` | ACTIVE_REVIEW | very high | very high | batch_5_blocked | active `CM-20260525-CA5703` review | review closure or explicit exception |
| `runtime_mapping/` | `docs/phase64_runtime_mapping`, `docs/phase67_source_design` | MOVE_LATER | medium | medium | batch_2_review | outside vault docs and source authority semantics | runtime mapping dashboard and operator approval |
| `frontiers/` | `05_ACTIVE_FRONTIERS`, `19_FRONTIER_PRESSURE`, `53_EMERGENT_FRONTIERS`, `53_GRAPH_INTELLIGENCE` | MOVE_LATER | medium | medium | batch_2_review | needs frontier dashboard | frontier dashboard and link scan |
| `external_research/` | `50_EXTERNAL_RESEARCH`, `63_EXTERNAL_RESEARCH_COMPRESSION`, `68_DISCOVERY_COOLDOWN` | HIGH_LINK_RISK | high | very high | batch_4_high_risk | source density and references | external dashboard, link inventory, operator approval |
| `archive/` | `69_COMPRESSION_EXECUTOR`, `73_COMPRESSION_ARCHIVE`, `74_SECONDARY_MEMORY_REDUCTION` | HIGH_LINK_RISK | high | high | batch_3_archive / batch_4_high_risk | archive isolation and active metric semantics | archive dashboard, eligibility registry, operator approval |
| `phase_freeze/` | root `PHASE_*CHECKPOINT*.md`, root `PHASE_*HANDOFF*.md` | MOVE_LATER | medium | low-medium | batch_2_review | needs phase-freeze manifest | phase-freeze index, manifest, operator approval |
| `dashboards/` | `00_DASHBOARD`, `80_CONTRADICTION_DASHBOARD`, `85_SESSION_EDGE_DASHBOARD`, `90_EXECUTABLE_DASHBOARD`, `95_EXECUTABLE_FARMING_DASHBOARD`, `90_MASTER_INDEX` | MOVE_BLOCKED | very high | high | batch_5_blocked | dashboard/master relink risk | dashboard hub activation and full relink plan |

## Outputs

- `batch_1_safe`: topology skeletons only
- `batch_2_review`: phase-freeze, frontier, runtime mapping planning candidates
- `batch_3_archive`: archive eligibility candidates only, no moves
- `batch_4_high_risk`: external research, compression/archive, decision memory
- `batch_5_blocked`: active review, executable, contradiction memory, master/dashboard surfaces
- `migration_readiness`: `NOT_READY`

## Final Stop Conditions

- active review affected,
- executable blocker affected,
- dashboard/master relink not ready,
- link inventory missing,
- archive registry uncertain,
- operator approval missing,
- rollback plan missing,
- dirty unapproved git state.

## Safety

No migration is authorized.

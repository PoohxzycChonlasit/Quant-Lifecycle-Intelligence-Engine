# Obsidian Folder Mapping

## Purpose

Map current folders to possible future normalized groups. This is advisory and does not authorize migration.

## Old To Future Mapping

| old folder / file group | future group | migration priority | notes |
|---|---|---|---|
| `00_DASHBOARD` | `dashboards/master_dashboard/` | medium | Keep existing until dashboard hub exists. |
| `90_MASTER_INDEX` | `dashboards/master_dashboard/` | low | Master index should remain stable during early phases. |
| `23_COGNITION_MEMORY` | `memory/cognition/` | medium | Needs memory dashboard first. |
| `57_DECISION_MEMORY` | `memory/decision/` | medium | High density; preserve archived/captured substructure. |
| `60_MEMORY_DECAY` | `memory/decay/` | medium | Move only after memory dashboard. |
| `72_MEMORY_DEBT` | `memory/debt/` | medium | Link to compression/archive dashboard. |
| `76_CONTRADICTION_MEMORY` | `memory/contradiction/` | low | Active records; do not migrate while reviewing. |
| `11_EVIDENCE_PROMOTION` | `governance/promotion/` | medium | Promotion rules are governance-owned. |
| `66_GOVERNANCE_CONSOLIDATION` | `governance/action_center/` | medium | Current summary surface. |
| `67_INGESTION_GOVERNANCE` | `governance/ingestion/` | medium | Link external research first. |
| `81_CONTRADICTION_GOVERNANCE_ROUTER` | `governance/contradiction/` | low | Keep with contradiction stack until dashboard exists. |
| `87_EXECUTABLE_APPROVAL_GATE` | `governance/executable/` | low | Also belongs to executable stack. |
| `09_OPERATOR` | `review/operator/` | medium | Operator queue needs stable dashboard. |
| `78_CONTRADICTION_REVIEW_QUEUE` | `review/contradiction/` | low | Keep linked to contradiction memory. |
| `82_SESSION_EDGE_REVIEW` | `session_edge/review/` | low | Active; do not migrate now. |
| `91_EXECUTABLE_OPERATOR_REVIEW` | `review/executable/` | low | Keep linked to executable dashboard. |
| `01_EXECUTABLE_TRUTH` | `executables/truth/` | low | Authority-sensitive. |
| `86_EXECUTABLE_REVIEW_QUEUE` | `executables/review_queue/` | low | Phase stack should migrate as a group. |
| `88_EXECUTABLE_BLOCKERS` | `executables/blockers/` | low | Active blockers; preserve. |
| `89_EXECUTABLE_UNLOCK` | `executables/unlock/` | low | Preserve link to blocker state. |
| `90_EXECUTABLE_DASHBOARD` | `executables/dashboard/` | low | Keep until dashboard hub exists. |
| `92_EXECUTABLE_EVIDENCE_FARMING` | `executables/farming/observatory/` | low | PH66 lineage should remain intact. |
| `93_EXECUTABLE_FARMING_REGISTRY` | `executables/farming/registry/` | low | Preserve target registry. |
| `94_EXECUTABLE_FARMING_PROGRESS` | `executables/farming/progress/` | low | Preserve progress semantics. |
| `95_EXECUTABLE_FARMING_DASHBOARD` | `executables/farming/dashboard/` | low | Keep dashboard policy. |
| `96_EXECUTABLE_UNLOCK_PRESSURE` | `executables/farming/pressure/` | low | Preserve pressure lineage. |
| `83_SESSION_EDGE_EVIDENCE_COLLECTOR` | `session_edge/collection/` | low | Move only with SESSION_EDGE group. |
| `84_SESSION_EDGE_INTAKE` | `session_edge/intake/` | low | Schema-sensitive. |
| `85_SESSION_EDGE_DASHBOARD` | `session_edge/dashboard/` | low | Keep until dashboard hub. |
| `05_ACTIVE_FRONTIERS` | `frontiers/active/` | medium | Needs frontier dashboard. |
| `19_FRONTIER_PRESSURE` | `frontiers/pressure/` | medium | Needs frontier dashboard. |
| `53_EMERGENT_FRONTIERS` | `frontiers/emergent/` | medium | Newly indexed. |
| `53_GRAPH_INTELLIGENCE` | `frontiers/graph/` | medium | Also graph intelligence domain. |
| `50_EXTERNAL_RESEARCH` | `external_research/sources/` | medium | High density; dashboard needed first. |
| `63_EXTERNAL_RESEARCH_COMPRESSION` | `external_research/compression/` | medium | Link to archive rules. |
| `68_DISCOVERY_COOLDOWN` | `external_research/cooldown/` | medium | Keep governance link. |
| `69_COMPRESSION_EXECUTOR` | `archive/compression/` | high planning, low migration | Already archive-like; move only after archive dashboard and eligibility registry. |
| `73_COMPRESSION_ARCHIVE` | `archive/compression_registry/` | medium | Registry-sensitive. |
| `74_SECONDARY_MEMORY_REDUCTION` | `archive/memory_reduction/` | medium | Registry-sensitive. |
| root `PHASE_*CHECKPOINT*.md` | `phase_freeze/checkpoint/` | medium | Requires phase-freeze index first. |
| root `PHASE_*HANDOFF*.md` | `phase_freeze/handoff/` | medium | Requires handoff index first. |
| `docs/phase64_runtime_mapping` | `runtime_mapping/phase64/` | low | Outside vault; plan only. |
| `docs/phase67_source_design` | `runtime_mapping/source_design/` | low | Outside vault; plan only. |

## Folders To Leave In Place Longest

- active review folders
- active blocker folders
- contradiction memory
- executable blocker/approval/unlock folders
- SESSION_EDGE review folder
- master index

## Mapping Caveat

Some current folders belong to two future groups. Example: `87_EXECUTABLE_APPROVAL_GATE` is both governance and executable. Future topology should use indexes and dashboards first, not immediate physical moves.

# Obsidian Move Estimate

## Estimated Folder Moves

| future group | current folders | estimated folder moves | estimated note moves | risk |
|---|---|---:|---:|---|
| `dashboards/` | `00_DASHBOARD`, `90_MASTER_INDEX`, dashboard phase folders | 6 | about 26 | high |
| `memory/` | `23_COGNITION_MEMORY`, `57_DECISION_MEMORY`, `60_MEMORY_DECAY`, `72_MEMORY_DEBT`, `76_CONTRADICTION_MEMORY` | 5 | about 124 | high |
| `governance/` | `11_EVIDENCE_PROMOTION`, `66_GOVERNANCE_CONSOLIDATION`, `67_INGESTION_GOVERNANCE`, `81_CONTRADICTION_GOVERNANCE_ROUTER`, `87_EXECUTABLE_APPROVAL_GATE` | 5 | about 23 | medium-high |
| `review/` | `09_OPERATOR`, `78_CONTRADICTION_REVIEW_QUEUE`, `82_SESSION_EDGE_REVIEW`, `91_EXECUTABLE_OPERATOR_REVIEW` | 4 | about 34 | very high |
| `executables/` | `01_EXECUTABLE_TRUTH`, `86_EXECUTABLE_REVIEW_QUEUE`, `88_EXECUTABLE_BLOCKERS`, `89_EXECUTABLE_UNLOCK`, `90_EXECUTABLE_DASHBOARD`, `92-96 executable farming folders` | 10 | about 45 | high |
| `session_edge/` | `82_SESSION_EDGE_REVIEW`, `83_SESSION_EDGE_EVIDENCE_COLLECTOR`, `84_SESSION_EDGE_INTAKE`, `85_SESSION_EDGE_DASHBOARD` | 4 | about 19 | very high |
| `frontiers/` | `05_ACTIVE_FRONTIERS`, `19_FRONTIER_PRESSURE`, `53_EMERGENT_FRONTIERS`, `53_GRAPH_INTELLIGENCE` | 4 | about 17 | medium |
| `external_research/` | `50_EXTERNAL_RESEARCH`, `63_EXTERNAL_RESEARCH_COMPRESSION`, `68_DISCOVERY_COOLDOWN` | 3 | about 335 | high |
| `archive/` | `69_COMPRESSION_EXECUTOR`, `73_COMPRESSION_ARCHIVE`, `74_SECONDARY_MEMORY_REDUCTION` | 3 | about 347 | high |
| `phase_freeze/` | root checkpoint and handoff files | 2 file groups | about 7 phase notes | medium |
| `runtime_mapping/` | `docs/phase64_runtime_mapping`, `docs/phase67_source_design` | 2 external doc groups | varies | medium |

## Estimated Note Moves

Rough total if all mapped groups moved: about `890+` notes, excluding unlisted older folders and external `docs/` groups.

Most notes are concentrated in:

- `archive/` candidate group: about `347`
- `external_research/` group: about `335`
- `memory/decision` group: about `104`

## Folders Safe First

Safe first means low conceptual risk, not authorized to move now:

- future empty topology stubs, if approved later
- root checkpoint/handoff after phase-freeze index exists
- low-density frontier folders after frontier dashboard exists
- old dashboard blueprint notes after dashboard hub exists

## High-Risk Folders

- `82_SESSION_EDGE_REVIEW`: active contradiction review
- `76_CONTRADICTION_MEMORY`: active contradiction state
- `86-96 executable folders`: executable blocker and authority state
- `50_EXTERNAL_RESEARCH`: high link volume and high note count
- `69_COMPRESSION_EXECUTOR`: high note count and archive metric sensitivity
- `57_DECISION_MEMORY`: high note count and graph/index dependencies
- `90_MASTER_INDEX`: central navigation
- `00_DASHBOARD`: operator entry point

## Rollback Concept

Any future migration must have:

- exact source-to-destination manifest
- pre-move git status and commit/tag
- link inventory before move
- old-path redirect/index notes or path map
- validation checklist for active reviews and dashboards
- single-batch rollback command plan
- operator approval before execution

## Safety

This estimate is advisory only and performs no moves.

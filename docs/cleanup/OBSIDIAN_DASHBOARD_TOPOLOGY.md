# Obsidian Dashboard Topology

## Future Dashboard Topology

Proposed future topology for dashboard navigation:

```text
dashboards/
  master_dashboard/
  memory_dashboard/
  review_dashboard/
  session_edge_dashboard/
  executable_dashboard/
  frontier_dashboard/
  governance_dashboard/
  external_research_dashboard/
  archive_dashboard/
  runtime_mapping_dashboard/
```

This topology is advisory only. It does not authorize creating, moving, or modifying dashboard notes.

## Domain Ownership

| future dashboard | owns | source folders |
|---|---|---|
| `master_dashboard/` | top-level navigation and state | `00_DASHBOARD`, `90_MASTER_INDEX` |
| `memory_dashboard/` | memory health, debt, decay, archive, decision/contradiction memory | `23_COGNITION_MEMORY`, `57_DECISION_MEMORY`, `60_MEMORY_DECAY`, `72_MEMORY_DEBT`, `76_CONTRADICTION_MEMORY` |
| `review_dashboard/` | active operator review queue across domains | `09_OPERATOR`, `78_CONTRADICTION_REVIEW_QUEUE`, `82_SESSION_EDGE_REVIEW`, `91_EXECUTABLE_OPERATOR_REVIEW` |
| `session_edge_dashboard/` | SESSION_EDGE contradiction review | `82_SESSION_EDGE_REVIEW`, `83_SESSION_EDGE_EVIDENCE_COLLECTOR`, `84_SESSION_EDGE_INTAKE`, `85_SESSION_EDGE_DASHBOARD` |
| `executable_dashboard/` | executable truth, blockers, approval, unlock, farming | `86_EXECUTABLE_REVIEW_QUEUE` through `96_EXECUTABLE_UNLOCK_PRESSURE` |
| `frontier_dashboard/` | active/emergent frontier pressure and graph linkage | `05_ACTIVE_FRONTIERS`, `19_FRONTIER_PRESSURE`, `53_EMERGENT_FRONTIERS`, `77_CONTRADICTION_GRAPH` |
| `governance_dashboard/` | promotion, ingestion, contradiction, executable governance | `11_EVIDENCE_PROMOTION`, `66_GOVERNANCE_CONSOLIDATION`, `67_INGESTION_GOVERNANCE`, `81_CONTRADICTION_GOVERNANCE_ROUTER`, `87_EXECUTABLE_APPROVAL_GATE` |
| `external_research_dashboard/` | external ingestion, source queues, watchlists | `50_EXTERNAL_RESEARCH`, `63_EXTERNAL_RESEARCH_COMPRESSION`, `68_DISCOVERY_COOLDOWN` |
| `archive_dashboard/` | archive/isolation visibility | `69_COMPRESSION_EXECUTOR`, `73_COMPRESSION_ARCHIVE`, `74_SECONDARY_MEMORY_REDUCTION` |
| `runtime_mapping_dashboard/` | source authority and runtime mapping planning | `docs/phase64_runtime_mapping`, `docs/phase67_source_design` |

## Normalization Rules

- Do not remove phase-scattered dashboards; add a hub above them.
- Preserve dashboard policy notes in their phase folders.
- Build dashboards from indexes, not raw folder scans.
- Treat review dashboards as advisory and operator-gated.
- Keep executable truth and runtime authority locked unless operator-reviewed evidence changes.
- Link checkpoint/handoff notes through phase-freeze topology in a later phase.

## Duplicate Dashboard Resolution

| duplicate area | resolution approach |
|---|---|
| executable vs executable farming | Keep separate domain detail dashboards, add unified executable dashboard hub. |
| contradiction vs SESSION_EDGE | Keep SESSION_EDGE as specialized child dashboard under review/contradiction. |
| operator vs governance | Operator dashboard shows actions; governance dashboard shows rules and blockers. |
| master index vs dashboard hub | Master index remains map; dashboard hub becomes active operational view. |
| memory vs archive | Memory dashboard summarizes active cognitive state; archive dashboard summarizes isolated/inactive density. |

## Recommended First Additive Dashboard In Future Phase

Create a `dashboard/README.md` or `dashboards/master_dashboard/INDEX.md` in a future approved phase. It should link existing dashboards only and not move any notes.

## Safety

Planning only. No runtime access, replay, bot operation, truth promotion, cleanup, move, archive, delete, or push is authorized.

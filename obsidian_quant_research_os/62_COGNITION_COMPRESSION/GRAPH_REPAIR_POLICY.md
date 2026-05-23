# Graph Repair Policy

## Status: ACTIVE — Phase 59E

## Purpose

Graph health monitoring identifies structural fragmentation in the knowledge graph. Orphan notes, broken entity chains, and isolated frontiers reduce the graph's navigability and signal that synthesis is disconnecting from its anchors.

## Graph Health States

| State              | Orphan Ratio | Broken Chains | Isolated Frontiers |
|--------------------|--------------|---------------|--------------------|
| HEALTHY            | < 0.30       | 0–1           | 0–1                |
| WARNING            | 0.30–0.49    | 2             | 2                  |
| HIGH_FRAGMENTATION | 0.50–0.64    | 3–4           | 3–4                |
| CRITICAL           | ≥ 0.65       | ≥ 5           | ≥ 5                |

## What Is Detected

- **Orphan notes**: Notes with zero outlinks AND zero inlinks within the scanned graph
- **Orphan clusters**: Folders containing ≥ 2 orphan notes
- **Broken entity chains**: Canonical entities with no inlinks from outside the entity folder
- **Isolated frontiers**: FRONTIER_*.md notes with no inlinks from outside `05_ACTIVE_FRONTIERS`
- **Governance gaps**: Synthesis notes missing both DM-* and ENTITY_* outlinks
- **Bidirectional density**: Fraction of directed links that are reciprocated

## Repair Actions (Manual Only)

- Connect orphan notes by adding `[[wikilinks]]` in related notes
- Promote isolated frontiers by linking from synthesis or memory notes
- Close governance gaps by referencing decision memory or canonical entities
- Broken entity chains require a synthesis note to reference the entity

## Safety

- NO autonomous link creation
- NO note movement or deletion
- Outputs written to `outputs/graph_repair/` only

# Local Graph Guide

## Purpose

Guide for using Obsidian's Local Graph View to navigate the cognition knowledge graph.

The Local Graph shows the neighborhood of a single note: notes directly linked to it, and notes linked to those (up to a configured depth).

---

## Recommended Entry Points

### Entity Roots (best starting nodes)

| Entity | Why Start Here |
|--------|----------------|
| `[[ENTITY_REPLAY_STARVATION]]` | Hub for all replay continuity research |
| `[[ENTITY_LIFECYCLE_FRACTURE]]` | Hub for lifecycle timing and phase gaps |
| `[[ENTITY_OBSERVABILITY_GAP]]` | Hub for queue fill and execution visibility |
| `[[ENTITY_EV_BLINDNESS]]` | Hub for market-making EV and quote pricing |

**Recommended local graph depth:** 2

---

### Frontier Roots

| Frontier | Connected Research |
|----------|--------------------|
| `[[FRONTIER_CONTINUITY_GAPS]]` | Replay continuity, lifecycle timing, bridge candidates |
| `[[FRONTIER_LIFECYCLE_TIMING]]` | Phase transitions, lifecycle fracture, timing analysis |
| `[[FRONTIER_OBSERVABILITY]]` | Queue fills, execution quality, observability |
| `[[FRONTIER_EV_BLINDNESS]]` | EV computation, quote optimization |

**Recommended local graph depth:** 2–3

---

### Synthesis Roots

Navigate to any novel synthesis note in `52_NOVEL_SYNTHESIS/` and open local graph at depth 2. This shows:
- All entities and frontiers the synthesis connects to
- Contributing source notes
- Bridge notes that led to the synthesis

---

## How to Open Local Graph

1. Open any note (entity, frontier, or synthesis)
2. Right-click the note tab → **Open local graph**
3. Set depth to 2 in the panel on the right
4. Apply REPLAY_INTELLIGENCE or GLOBAL_COGNITION filter preset

---

## Graph View Settings for Local Graph

```
Depth: 2
Show tags: off
Show attachments: off
Show existing files only: on
```

---

## Reading the Graph Colors

| Color | Meaning |
|-------|---------|
| 🟣 Purple | Novel Synthesis note |
| 🔴 Red | Emergent Frontier note |
| 🟠 Orange | Proposal note |
| 🟡 Yellow | Lifecycle/Replay research |
| 🟢 Green | External research source |
| 🔵 Cyan | Microstructure/Inventory research |
| ⚫ Grey | Machine artifact (bridge, candidate) |
| 🔵 Blue | Canonical entity |

---

## What Not to Do

- Do not act on graph patterns as research signals without operator review
- Do not promote nodes to FACT based on graph centrality
- Do not execute trading based on graph connectivity

---

## Governance

- truth_status: unverified
- advisory_only: true
- no_trading: true
- no_replay_execution: true

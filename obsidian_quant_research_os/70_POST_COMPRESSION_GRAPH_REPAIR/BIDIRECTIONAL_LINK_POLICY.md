# Bidirectional Link Policy

## Audit: Phase 60I — 2026-05-24

Policy governing link quality standards for decision-memory notes in the knowledge graph.

---

## Purpose

A bidirectional link exists when note A links to note B and note B links to note A (or to a common hub that links back). Bidirectional connectivity is the standard for well-integrated decision-memory notes.

Unidirectional links (outlinks with no inlinks, or inlinks with no outlinks) indicate a partially connected note that requires attention.

---

## Link Quality Tiers

| Tier | Inlinks | Outlinks | Classification | Quality |
|------|---------|----------|----------------|---------|
| Connected | ≥1 | ≥1 | Excluded from orphan scan | Good |
| Near-Miss | 0 | ≥1 | NEAR_MISS | Weak |
| True Orphan | 0 | 0 | TRUE_ORPHAN / DRAFT_STUB | Bad |
| Active Isolated | ≥1 | 0 | ACTIVE_ISOLATED | Weak |

---

## Link Target Priority

When proposing links for orphan notes, the scanner checks content against available targets:

1. **Frontier stems** (`05_ACTIVE_FRONTIERS/`, prefix `FRONTIER_`) — confidence: HIGH
2. **Entity stems** (`17_CANONICAL_ENTITIES/`, prefix `ENTITY_`) — confidence: MEDIUM

Content matching uses both exact stem name and a cleaned version (underscores → spaces, lowercase). Up to 3 link candidates are proposed per note.

---

## Wikilink Format

All proposed links follow Obsidian wikilink format:
```
[[STEM_NAME]]
[[STEM_NAME|Display Text]]
```

The scanner proposes the stem name without display text. Operators may add display text when applying.

---

## What a Good Decision-Memory Note Links To

A fully connected decision-memory note should have:
- **At least one outlink** to a frontier note (`[[FRONTIER_*]]`) or entity note (`[[ENTITY_*]]`)
- **At least one inlink** from a synthesis note, frontier note, or another decision note

Notes that only reference external concepts (outside the scanned folder set) will appear as near-misses because the scanner only counts intra-vault wikilinks within the monitored folders.

---

## Governance Anchor Requirement

Decision notes in ACTIVE state should be anchored to at least one governance structure:
- A frontier note in `05_ACTIVE_FRONTIERS/`
- A canonical entity in `17_CANONICAL_ENTITIES/`
- A synthesis note in `52_NOVEL_SYNTHESIS/` or `53_EMERGENT_FRONTIERS/`

Notes that lack this anchor are candidates for the `add_frontier_link` or `add_wikilink` actions in the repair plan.

---

## Scan Coverage

The link graph covers notes in:
- `57_DECISION_MEMORY`
- `05_ACTIVE_FRONTIERS`
- `17_CANONICAL_ENTITIES`
- `52_NOVEL_SYNTHESIS`
- `53_EMERGENT_FRONTIERS`
- `56_QUANT_REASONING_LAYER`
- `18_COGNITION_PROPOSALS`

Notes outside these folders are not counted as inlink sources. A decision note that is only linked from `00_DASHBOARD/` will still appear as having 0 inlinks in this scan.

---

## No Autonomous Link Creation

The post-compression graph repair module is advisory only. It:
- Does NOT add wikilinks to notes
- Does NOT create new notes
- Does NOT modify existing link structure

All link additions are operator actions, applied manually after reviewing the repair plan.

---

## Related Policies

- [[DECISION_ORPHAN_POLICY]] — orphan classification definitions
- [[GRAPH_REPAIR_PLAN]] — repair priority and action plan
- [[COMPRESSION_REVIEW_QUEUE]] — upstream compression decisions

---
title: Semantic Expansion Limits
layer: governance
priority: MEDIUM
created: 2026-05-23
phase: 59D
---

# Semantic Expansion Limits

## Purpose

Semantic expansion occurs when research concepts multiply without corresponding growth in operator understanding. Limits prevent the vault from becoming a liability rather than an asset.

## Capacity Limits by Layer

| Layer | Folder | NORMAL | WARNING | HIGH | CRITICAL |
|-------|--------|--------|---------|------|----------|
| Canonical entities | 17_CANONICAL_ENTITIES | 0-19 | 20-34 | 35-49 | 50+ |
| Active frontiers | 05_ACTIVE_FRONTIERS | 0-3 | 4-6 | 7-9 | 10+ |
| External queue | 50_EXTERNAL_RESEARCH | 0-149 | 150-249 | 250-349 | 350+ |
| Decision memory (total) | 57_DECISION_MEMORY | 0-39 | 40-69 | 70-99 | 100+ |

## Orphan Note Limit

Orphan notes (no wikilinks in or out) represent disconnected knowledge:

| Orphan Ratio | State |
|-------------|-------|
| < 40% | NORMAL |
| 40-49% | WARNING |
| 50-59% | HIGH |
| >= 60% | CRITICAL |

When GRAPH_PRESSURE is CRITICAL, new notes should not be created until the orphan ratio decreases. Link-building sessions (adding wikilinks to existing notes) are prioritized.

## External Research as % of Vault

External research that exceeds 35-50% of total vault is crowding out active cognition:

| External % | State |
|-----------|-------|
| < 20% | NORMAL |
| 20-34% | WARNING |
| 35-49% | HIGH |
| >= 50% | CRITICAL |

At CRITICAL, external research is not being processed into the active research layer. Processing the queue takes priority over ingesting new external research.

## Semantic Depth vs. Breadth

The vault should maintain depth over breadth. A vault with 100 well-linked notes is more valuable than 1000 orphan notes. Expansion limits enforce this principle.

See also: [[PRESSURE_POLICY]], [[MEMORY_DEBT_MODEL]], [[ONTOLOGY_GROWTH_RULES]]

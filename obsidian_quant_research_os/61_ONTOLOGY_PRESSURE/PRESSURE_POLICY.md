---
title: Ontology Pressure Policy
layer: governance
priority: HIGH
created: 2026-05-23
phase: 59D
---

# Ontology Pressure Policy

## Purpose

The Ontology Pressure Monitor tracks the growth trajectory of the research vault and its semantic structures. It provides early warning signals before the vault becomes cognitively unmanageable.

## Scope

Monitors 7 pressure dimensions:

| Dimension | Measures |
|-----------|----------|
| ENTITY_CAPACITY | Canonical entity count vs. capacity |
| ENTITY_MEMORY_DEBT | Total vault note count |
| ENTITY_PRESSURE | Decision memory volume (proxy for governance load) |
| FRONTIER_PRESSURE | Active frontier note count |
| QUEUE_PRESSURE | External research queue size |
| GRAPH_PRESSURE | Orphan note ratio from graph analysis |
| EXTERNAL_RESEARCH_PRESSURE | External queue as fraction of total vault |

## Pressure States

| State | Meaning |
|-------|---------|
| NORMAL | Below warn threshold — no action needed |
| WARNING | Approaching capacity — operator awareness required |
| HIGH | At capacity — operator review recommended |
| CRITICAL | Over capacity — active operator intervention needed |

## Safety Constraints

- NO runtime mutation
- NO replay execution
- NO entity creation
- NO ontology expansion
- NO archive mutation
- Advisory only — all outputs are read-only monitoring
- All vault action requires operator decision

## Response to CRITICAL States

When any dimension reaches CRITICAL:

1. Operator reviews that dimension's advisory output
2. Operator decides on a specific remediation action (e.g., archive stale notes, process external queue, retire old frontiers)
3. Hermes tracks the improvement on next run

No automated remediation occurs. The system monitors and reports. Operators act.

## Review Cadence

Ontology pressure is checked after each significant vault growth event, or at minimum weekly.

See also: [[ENTITY_CAPACITY_MODEL]], [[MEMORY_DEBT_MODEL]], [[ONTOLOGY_GROWTH_RULES]], [[SEMANTIC_EXPANSION_LIMITS]]

---
title: Ontology Growth Rules
layer: governance
priority: MEDIUM
created: 2026-05-23
phase: 59D
---

# Ontology Growth Rules

## Purpose

These rules govern when new ontological elements (entities, frontiers, synthesis notes, proposals) may be created. They prevent unbounded semantic growth.

## Core Rules

### 1. No Entity Creation Under Pressure

When ENTITY_CAPACITY is WARNING or above, no new canonical entities may be created until existing entities are reviewed and potentially consolidated.

### 2. No New Frontiers Under Frontier Pressure

When FRONTIER_PRESSURE is HIGH or CRITICAL, no new frontier notes (FRONTIER_*.md) may be created until existing frontiers advance to synthesis, decision, or archival.

### 3. Queue Processing Before Addition

When QUEUE_PRESSURE is HIGH or CRITICAL, new items must not be added to 50_EXTERNAL_RESEARCH until at least 20% of existing queue items have been processed.

### 4. One-In-One-Out for Entities

For every new canonical entity added, an existing entity must be:
- Consolidated into another entity, or
- Retired with documented rationale, or
- Split into more precise entities (net-zero or net-negative change)

### 5. Graph Linkage Requirement

New research notes must include at least one wikilink to an existing note before being considered complete. Orphan notes increase GRAPH_PRESSURE.

### 6. Decision Memory Volume Limit

When ENTITY_PRESSURE is CRITICAL (decision volume >= 100), new decision memory records may only be created for ACCEPTED decisions that must be formally recorded. PROPOSED records are deferred until volume decreases below HIGH.

## Enforcement

These rules are advisory. The monitor reports violations; the operator enforces compliance.

See also: [[PRESSURE_POLICY]], [[ENTITY_CAPACITY_MODEL]], [[SEMANTIC_EXPANSION_LIMITS]]

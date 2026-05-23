---
title: Entity Capacity Model
layer: governance
priority: HIGH
created: 2026-05-23
phase: 59D
---

# Entity Capacity Model

## Purpose

Canonical entities (17_CANONICAL_ENTITIES/) are the foundational concepts of the research ontology. Each entity represents a named, irreducible research concern. The capacity model ensures entities remain bounded and well-understood.

## Thresholds

| Level | Entity Count | Action |
|-------|-------------|--------|
| NORMAL | 0-19 | No action needed |
| WARNING | 20-34 | Review before adding new entities |
| HIGH | 35-49 | Freeze new entity creation pending review |
| CRITICAL | >= 50 | Active consolidation required |

## Current State

As of Phase 59D, the vault contains 6 canonical entities:

- ENTITY_CONTINUITY_DRIFT
- ENTITY_CONTRADICTION_PRESSURE
- ENTITY_EV_BLINDNESS
- ENTITY_LIFECYCLE_FRACTURE
- ENTITY_OBSERVABILITY_GAP
- ENTITY_REPLAY_STARVATION

This is well within NORMAL capacity.

## Entity Proliferation Risk

Entity proliferation occurs when:
1. New entities are added without retiring equivalent older entities
2. Entities overlap in semantic scope without explicit consolidation
3. External research triggers entity creation without operator review

The monitor provides early warning. Entity creation decisions remain with the operator.

## Consolidation Protocol

When entity count reaches WARNING:
1. Audit existing entities for semantic overlap
2. Merge overlapping entities where appropriate
3. Document the consolidation rationale in the entity file
4. Update all cross-references

See also: [[PRESSURE_POLICY]], [[ONTOLOGY_GROWTH_RULES]]

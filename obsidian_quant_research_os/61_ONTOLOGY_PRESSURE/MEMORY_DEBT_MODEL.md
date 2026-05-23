---
title: Memory Debt Model
layer: governance
priority: HIGH
created: 2026-05-23
phase: 59D
---

# Memory Debt Model

## Purpose

Memory debt measures the accumulated cognitive load from vault growth. A vault with too many notes relative to operator review capacity becomes unreliable — important notes are buried, connections are missed, and contradictions go undetected.

## Thresholds

| Level | Note Count | Action |
|-------|-----------|--------|
| NORMAL | 0-399 | Healthy growth |
| WARNING | 400-599 | Monitor growth rate |
| HIGH | 600-799 | Prioritize review queue |
| CRITICAL | >= 800 | Halt new note creation; process queue |

## Current State

As of Phase 59D: 826 notes (CRITICAL). The primary driver is the 50_EXTERNAL_RESEARCH ingestion queue (364 notes, 44% of vault). This queue has grown faster than operator review capacity.

## Debt Components

| Source | Notes | Share |
|--------|-------|-------|
| External research queue | ~364 | 44% |
| Decision memory | ~104 | 13% |
| All other folders | ~358 | 43% |

## Debt Reduction Strategy

1. **Process external queue**: Review and extract insights from 50_EXTERNAL_RESEARCH into active structures. Archive processed notes.
2. **Decision memory cleanup**: Archive INVALIDATED and completed decision records.
3. **Synthesis consolidation**: Merge related synthesis notes.
4. **Frontier retirement**: Archive frontiers that have been fully researched.

## External Queue Pressure

When external_queue_pct >= 35% (HIGH threshold), the external ingestion queue is crowding out active research. Priority: process or archive old queue items before adding new ones.

See also: [[PRESSURE_POLICY]], [[ENTITY_CAPACITY_MODEL]], [[SEMANTIC_EXPANSION_LIMITS]]

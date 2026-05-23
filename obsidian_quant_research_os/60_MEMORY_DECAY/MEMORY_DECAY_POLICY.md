---
title: Memory Decay Policy
layer: governance
priority: HIGH
created: 2026-05-23
phase: 59C
---

# Memory Decay Policy

## Purpose

This policy governs how the Hermes Research Worker evaluates cognition memory health and identifies notes that have become stale or disconnected from active research frontiers. All outputs are advisory. No vault mutations occur automatically.

## Scope

- Applies to: 05_ACTIVE_FRONTIERS, 12_CONTRADICTIONS, 18_COGNITION_PROPOSALS, 19_FRONTIER_PRESSURE, 23_COGNITION_MEMORY, 52_NOVEL_SYNTHESIS, 53_EMERGENT_FRONTIERS, 55_QUANT_LEARNING_OS, 56_QUANT_REASONING_LAYER, 57_DECISION_MEMORY (ACCEPTED/REJECTED/INVALIDATED)
- Excludes: outputs/, runtime/, trading infrastructure, replay systems, .env/secrets

## Decay Score Model

Each note receives a decay score from 0 to 100:

| Component | Value |
|-----------|-------|
| Base score | 60 |
| Age decay | -0.5/day, capped -40 |
| Link bonus | +2.5/link, capped +20 |
| Frontier link bonus | +5/link, capped +15 |
| Decision link bonus | +4/link, capped +10 |
| Attention bonus | ACTIVE +10, HOT +7, WARM +3 |
| Contradiction penalty | -5/ref, capped -20 |
| Never-revisited penalty | -10 (age < 0.5 days) |
| Operator touch bonus | +5/touch, capped +15 |

## Memory States

| State | Score Threshold |
|-------|----------------|
| ACTIVE | >= 70 |
| COOLING | >= 40 |
| STALE | >= 15 |
| ARCHIVED | < 15 |

## Safety Constraints

- NO automatic note movement
- NO vault writes during scoring
- NO runtime mutation
- NO replay execution
- NO frontier creation
- NO ontology expansion
- NO decision promotion
- All outputs: advisory only
- Operator reviews all archive candidates before any manual action

## Review Cadence

Operator reviews decay status weekly. Archive decisions are manual and deliberate, never automated.

See also: [[STALE_SUPPRESSION]], [[MEMORY_LIFECYCLE]], [[DECAY_SCORING_MODEL]]

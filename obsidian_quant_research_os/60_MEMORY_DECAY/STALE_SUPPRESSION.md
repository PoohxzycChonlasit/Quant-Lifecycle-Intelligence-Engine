---
title: Stale Suppression Policy
layer: governance
priority: HIGH
created: 2026-05-23
phase: 59C
---

# Stale Suppression Policy

## Purpose

Stale suppression prevents the accumulation of disconnected, unreferenced notes from degrading cognition quality. Notes that have low decay scores are surfaced for operator review — they are never automatically deleted, moved, or modified.

## Stale Classification

A note is classified STALE when its decay score falls in [15, 40). It is classified ARCHIVED when score < 15.

### Common Stale Patterns

1. **Orphan notes** — no wikilinks to/from active frontiers or decision memory
2. **Age-only decay** — note created >80 days ago with no review touches and no link updates
3. **Contradiction-heavy** — referenced in multiple contradictions without resolution
4. **Abandoned proposals** — cognition proposals that were never advanced to decision memory

## Suppression Actions (Operator-Only)

When an operator reviews a stale candidate, they may:

- **Refresh** — add new links, update content, trigger re-score
- **Archive** — manually move to ARCHIVED/ subfolder within 60_MEMORY_DECAY/
- **Promote** — if the note contains still-valid insight, elevate to active frontier
- **Retire** — tag as `status: retired` in frontmatter; leave in place

No automated suppression occurs. All actions are deliberate.

## Stale Memory Pressure Thresholds

| Level | Stale % of Vault |
|-------|-----------------|
| OK | < 40% |
| WARNING | 40-70% |
| CRITICAL | >= 70% |

High stale percentages indicate cognition bloat: the vault has grown faster than operator review capacity. Address by halting new frontier creation until stale backlog is reduced.

See also: [[MEMORY_DECAY_POLICY]], [[MEMORY_LIFECYCLE]]

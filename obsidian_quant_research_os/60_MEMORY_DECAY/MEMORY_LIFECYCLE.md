---
title: Memory Lifecycle
layer: governance
priority: MEDIUM
created: 2026-05-23
phase: 59C
---

# Memory Lifecycle

## Overview

Every note in the research vault has a lifecycle governed by activity signals: link frequency, frontier connections, decision references, operator touches, and contradiction exposure.

## Lifecycle Stages

```
ACTIVE (score >= 70)
  |
  | [age accumulates, links decay, no review]
  v
COOLING (score 40-69)
  |
  | [further isolation, no operator engagement]
  v
STALE (score 15-39)
  |
  | [operator identifies as archive candidate]
  v
ARCHIVED (score < 15)
```

Transitions are advisory only. The system computes scores and reports — the operator decides on vault actions.

## Re-animation

A note can move back toward ACTIVE by:
- Being linked from an active frontier note
- Being referenced in a new decision memory record
- Receiving an operator review touch (REVIEWED marker, ## Operator Notes section, or `author: operator` in frontmatter)
- Being linked from a contradiction resolution

## Lifecycle vs. Attention Tier

- **Attention tier** (ACTIVE/HOT/WARM/COLD/ARCHIVED) is computed from folder-level recency using file mtime
- **Decay state** (ACTIVE/COOLING/STALE/ARCHIVED) is per-note and considers link density, operator engagement, and contradiction exposure

A folder can be in the HOT attention tier while containing individual notes in STALE decay state.

## Lifecycle and Decision Memory

Decision memory records (DM-*) in ACCEPTED, REJECTED, INVALIDATED folders are included in decay scoring. A decision record that was never linked from any subsequent reasoning or synthesis note will gradually accumulate age decay. This signals that the decision may need re-examination or archival.

See also: [[MEMORY_DECAY_POLICY]], [[DECAY_SCORING_MODEL]], [[STALE_SUPPRESSION]]

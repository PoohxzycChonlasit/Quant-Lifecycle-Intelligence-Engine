---
title: Decay Scoring Model
layer: governance
priority: MEDIUM
created: 2026-05-23
phase: 59C
---

# Decay Scoring Model

## Formula

```
score = clamp(BASE + age_component + link_component + frontier_component
              + decision_component + attention_component
              + operator_component - contradiction_component
              - never_revisited_penalty, 0, 100)
```

## Component Definitions

### Base Score
`BASE_SCORE = 60.0`

Every note starts at 60. This represents a neutral state with no signals.

### Age Decay
```
age_component = -min(last_review_days * 0.5, 40.0)
```
A note loses 0.5 points per day since last review, capped at -40. A 80-day-old note with no touch reaches maximum age decay.

`last_review_days` = days since file modification time.

### Link Bonus
```
link_component = min(link_frequency * 2.5, 20.0)
```
General wikilinks `[[...]]` in the note body. Each link contributes +2.5, capped at +20 (8 links saturates).

### Frontier Link Bonus
```
frontier_component = min(frontier_links * 5.0, 15.0)
```
Links matching `[[FRONTIER_*]]`. Stronger signal than general links. 3 frontier links saturate (+15).

### Decision Link Bonus
```
decision_component = min(decision_links * 4.0, 10.0)
```
Links matching `[[DM-*]]`. Signals connection to governed decisions. 2.5 links saturate (+10).

### Attention Pressure Bonus
```
attention_component = ATTENTION_BONUSES[folder_tier]
# ACTIVE: +10, HOT: +7, WARM: +3, COLD: +0, ARCHIVED: +0
```
Folder-level attention tier, computed from most-recent file mtime in the folder.

### Operator Touch Bonus
```
operator_component = min(operator_touch_count * 5.0, 15.0)
```
Counted from: presence of `REVIEWED` marker, `## Operator Notes` section, or `author: operator` in frontmatter. 3 touches saturate (+15).

### Contradiction Penalty
```
contradiction_component = min(contradiction_count * 5.0, 20.0)
```
Counted from: `[[CONTRADICTION_*]]` wikilinks or `contradiction` word in content. Contradicted notes are less reliable.

### Never-Revisited Penalty
```
never_revisited_penalty = 10.0  if last_review_days < 0.5 else 0.0
```
A note modified less than 12 hours ago but never revisited by operator is penalized. Prevents brand-new unreviewed notes from appearing ACTIVE.

## Score-to-State Mapping

| Score | State |
|-------|-------|
| >= 70 | ACTIVE |
| >= 40 | COOLING |
| >= 15 | STALE |
| < 15  | ARCHIVED |

## Archive Candidate Criteria

A note is an archive candidate when: `state == ARCHIVED` (score < 15), surfaced in `archive_candidates.json`. The list is capped at 30 entries sorted by ascending score.

See also: [[MEMORY_DECAY_POLICY]], [[MEMORY_LIFECYCLE]]

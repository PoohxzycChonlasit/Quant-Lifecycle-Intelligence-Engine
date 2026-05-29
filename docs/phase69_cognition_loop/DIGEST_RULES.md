# Digest Rules

Phase: PH69C
Status: RULE_MODEL
Research state: PLANNING

## Scope Rules

| Rule | Requirement |
|---|---|
| Research-only | digests summarize cognition state only |
| No execution | no runtime mutation, replay, bot, live action, or trading |
| No truth promotion | digest language must preserve advisory status |
| Operator-final | digest actions require operator review |
| Cooldown-aware | daily and weekly digests must avoid duplicate spam |
| Archive-safe | digests may identify archive candidates but cannot move or archive files |
| Lineage-preserving | source, contradiction, evidence, and decision links remain visible |

## Daily Rules

| Area | Rule |
|---|---|
| watchlist changes | include only material deltas or priority movement |
| new contradictions | include all new HIGH/CRITICAL items and summarize lower priority items |
| frontier growth | include hotspots and new contradiction links |
| blockers | always include top blocker when executable truth remains locked |
| stale memory | summarize stale items without forcing cleanup |
| review progress | show readiness changes and next review gates |

## Weekly Rules

| Area | Rule |
|---|---|
| research trends | summarize phase and memory pressure direction |
| session-edge status | preserve REVIEWING state unless operator changes it |
| executable blockers | keep `PATH_JOIN_0_77` as top blocker until explicitly cleared |
| frontier hotspots | show growth, not promotion |
| external research | show source load and dedup risk |
| archive growth | list candidates only |
| operator actions | prioritize decisions requiring human review |

## Priority Rules

| Priority | Digest Handling |
|---|---|
| CRITICAL | appears in daily digest and may trigger blocker alert on change |
| HIGH | appears in daily digest while active |
| MEDIUM | appears in daily or weekly digest based on movement |
| LOW | appears in weekly digest unless stale pressure rises |

## Outputs

- `daily_sections`: `6`
- `weekly_sections`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69D operator notifications`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.

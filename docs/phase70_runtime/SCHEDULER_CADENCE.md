# Scheduler Cadence

Phase: PH70B
Status: CADENCE_MODEL
Scheduler state: PLANNING

## Cadence Table

| Cadence | Loop | Purpose | Inputs | Outputs |
|---|---|---|---|---|
| 5m | WATCH_LOOP | detect material watchlist movement | SESSION_EDGE, EXECUTABLE, CONTRADICTIONS, FRONTIERS, EXTERNAL_RESEARCH, RUNTIME_MAPPING | watchlist delta plan |
| 15m | REVIEW_QUEUE | refresh operator review priorities | contradictions, blockers, review requests, stale candidates | review queue plan |
| 1h | DIGEST_CHECK | determine digest readiness and cooldown state | digest sections, notification state, watchlist changes | digest readiness plan |
| 6h | STALE_SCAN | identify stale cognition candidates | stale memory, inactive review items, archive eligibility signals | stale candidate plan |
| 24h | DAILY_DIGEST | summarize daily research cognition | watchlist changes, new contradictions, frontier growth, blockers, stale memory, review progress | daily digest plan |
| 7d | WEEKLY_DIGEST | summarize weekly research trends | research trends, session-edge status, executable blockers, frontier hotspots, external research, archive growth, operator actions | weekly digest plan |

## Cooldowns

| Loop | Cooldown Rule |
|---|---|
| WATCH_LOOP | suppress duplicate unchanged deltas inside a 5m planning window |
| REVIEW_QUEUE | suppress unchanged queue summaries inside a 15m planning window |
| DIGEST_CHECK | suppress duplicate readiness notices inside a 1h planning window |
| STALE_SCAN | suppress unchanged stale candidate sets inside a 6h planning window |
| DAILY_DIGEST | one daily digest plan per 24h window |
| WEEKLY_DIGEST | one weekly digest plan per 7d window |

## Outputs

- `loop_count`: `6`
- `scheduler_state`: `PLANNING`
- `top_scheduler_gap`: `automation approval boundary`
- `expected_next_phase`: `PH70C runtime source contract`

## Safety

Docs only. No runtime reads. No execution. No bot. No scheduler creation.

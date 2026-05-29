# PH70B Scheduler Planning

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Scheduler state: PLANNING
Expected next phase: PH70C runtime source contract

## Context

PH70A defined the Hermes research runtime as a Research OS planning layer. PH70B defines scheduler cadence for research loops only. It does not create automations, run jobs, inspect runtime repositories, execute replay, operate bots, or approve executable truth.

## Scheduler Loops

| Cadence | Loop | Inputs | Outputs | Operator Requirement | Blocked State |
|---|---|---|---|---|---|
| 5m | WATCH_LOOP | watchlists, blockers, review state | watchlist delta plan | review material changes | runtime read requested |
| 15m | REVIEW_QUEUE | contradictions, blockers, review requests | prioritized review queue plan | decide state, scope, or deferral | missing operator reason |
| 1h | DIGEST_CHECK | digest readiness, cooldowns, watchlist movement | digest readiness plan | review readiness only | duplicate digest |
| 6h | STALE_SCAN | stale memory, inactive reviews, archive signals | stale candidate plan | decide retain, refresh, or future archive | high-link risk |
| 24h | DAILY_DIGEST | daily digest sections | daily digest plan | review daily action list | critical blocker separately escalated |
| 7d | WEEKLY_DIGEST | weekly digest sections | weekly digest plan | review strategic actions | hidden unresolved action |

## Outputs

- `loop_count`: `6`
- `scheduler_state`: `PLANNING`
- `top_scheduler_gap`: `automation approval boundary`
- `expected_next_phase`: `PH70C runtime source contract`

## Safety

- Docs only.
- No runtime reads.
- No runtime mutation.
- No replay.
- No execution.
- No bot.
- No scheduler creation.
- No executable approval.
- No truth promotion.
- No push.

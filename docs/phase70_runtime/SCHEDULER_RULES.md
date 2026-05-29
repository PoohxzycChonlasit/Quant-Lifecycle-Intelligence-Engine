# Scheduler Rules

Phase: PH70B
Status: RULE_MODEL
Scheduler state: PLANNING

## Rules

| Rule | Requirement |
|---|---|
| Planning-only | scheduler design may define cadence but must not create, update, or run automations |
| Research-only | loops summarize Hermes research cognition only |
| No runtime reads | scheduler planning cannot inspect runtime repositories or logs |
| No execution | scheduler planning cannot run replay, bot, live, trading, or executable tasks |
| Operator-required | future automation scope requires explicit operator approval |
| Cooldown-aware | repeated low-change outputs must be suppressed or aggregated |
| Blocker-safe | active blockers remain advisory and cannot be cleared by scheduler cadence |
| Archive-safe | stale and archive loops cannot move, rename, delete, relink, or archive files |

## Blocked States

| Blocked State | Handling |
|---|---|
| runtime read requested | block until future read-only source contract exists |
| runtime mutation requested | forbidden |
| replay or execution requested | forbidden |
| bot operation requested | forbidden |
| executable approval requested | forbidden |
| truth promotion requested | forbidden |
| archive action requested | forbidden in scheduler planning |
| automation creation requested | block until explicit future operator approval |

## Operator Requirements

| Loop | Operator Requirement |
|---|---|
| WATCH_LOOP | review material changes only |
| REVIEW_QUEUE | decide state, scope, deferral, or reason |
| DIGEST_CHECK | review digest readiness if surfaced |
| STALE_SCAN | decide retain, refresh, or future archive |
| DAILY_DIGEST | review action list |
| WEEKLY_DIGEST | review strategic action list |

## Top Scheduler Gap

`top_scheduler_gap`: `automation approval boundary`

PH70B does not create automation. PH70C should define the runtime source contract before any runtime-adjacent source planning occurs.

## Outputs

- `loop_count`: `6`
- `scheduler_state`: `PLANNING`
- `top_scheduler_gap`: `automation approval boundary`
- `expected_next_phase`: `PH70C runtime source contract`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.

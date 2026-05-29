# Scheduler Model

Phase: PH70B
Status: READ_ONLY_DESIGN
Scheduler state: PLANNING

## Purpose

The scheduler model defines planning-only cadence for Hermes Research OS loops. It does not create automations, run jobs, read runtime systems, mutate files, execute replay, operate bots, or approve executable truth.

## Scheduler Loops

| Loop | Cadence | Inputs | Outputs | Cooldown | Operator Requirement | Blocked State |
|---|---|---|---|---|---|---|
| WATCH_LOOP | 5m | watchlists, blocker state, review state, frontier pressure | watchlist delta plan | suppress duplicates within 5m window | operator reviews material changes | runtime read requested, executable blocker unresolved |
| REVIEW_QUEUE | 15m | contradictions, blockers, review-required alerts, stale candidates | prioritized review queue plan | suppress unchanged queue repeats for 15m | operator decides state, scope, or deferral | missing operator reason, active blocker |
| DIGEST_CHECK | 1h | watchlist deltas, digest readiness, notification cooldowns | digest readiness plan | suppress duplicate readiness within 1h | operator reviews readiness only | duplicate digest, low actionability |
| STALE_SCAN | 6h | stale memory candidates, inactive watch targets, review age | stale scan candidate plan | suppress unchanged stale set for 6h | operator decides retain, refresh, or future archive | high-link risk, active review |
| DAILY_DIGEST | 24h | daily sections, watchlist changes, contradictions, blockers, review progress | daily digest plan | one digest per 24h planning window | operator reviews action list | unresolved critical blocker remains separately escalated |
| WEEKLY_DIGEST | 7d | weekly sections, trends, archive growth, operator actions | weekly digest plan | one digest per 7d planning window | operator reviews strategic actions | hidden unresolved action, active review |

## Outputs

- `loop_count`: `6`
- `scheduler_state`: `PLANNING`
- `top_scheduler_gap`: `automation approval boundary`
- `expected_next_phase`: `PH70C runtime source contract`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.

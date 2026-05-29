# Cognition Notifications

Phase: PH69B
Status: NOTIFICATION_DESIGN
Research state: PLANNING

## Purpose

Cognition notifications define advisory operator messages for research review. Notifications summarize state and pressure; they do not mutate state, approve evidence, execute runtime actions, or promote truth.

## Notification Types

| Notification | Purpose | Trigger | Priority | Cooldown | Operator Action |
|---|---|---|---|---|---|
| DAILY_DIGEST | summarize active research watchlists | daily active watchlist state | MEDIUM | 24 hours | review active blockers and next actions |
| WEEKLY_DIGEST | summarize slow-moving research areas | weekly frontier, external, archive, and memory state | LOW | 7 days | review stale and low-pressure items |
| CONTRADICTION_ALERT | surface contradiction changes | new contradiction, state change, HIGH/CRITICAL pressure | HIGH | immediate on change, then 24 hours | review contradiction state and evidence |
| FRONTIER_ALERT | surface frontier cognition pressure | new frontier, strong synthesis, contradiction link | MEDIUM | 72 hours | decide whether to keep watching or propose review |
| BLOCKER_ALERT | surface executable or governance blockers | `PATH_JOIN_0_77`, runtime truth, MOS, executable PnL, or governance blocker movement | CRITICAL | immediate on change, then 24 hours | decide evidence scope or keep blocked |
| WATCHLIST_PROGRESS | show progress without urgent escalation | sample count, review readiness, gate movement, gap closure | MEDIUM | 24 hours | decide whether progress changes review priority |
| STALE_MEMORY | identify old unresolved cognition | stale review, stale memory, inactive source with link risk | LOW | 7 days | decide retain, refresh, or future archive candidate |

## Anti-Spam Rules

- Suppress duplicate LOCKED/BLOCKED messages unless blocker state changes.
- Aggregate low-priority watchlist movement into digests.
- Send immediate alerts only for new HIGH/CRITICAL pressure or operator-relevant state changes.
- Never notify as if executable approval has occurred.

## Outputs

- `watchlist_count`: `6`
- `notification_count`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69C daily digests`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.

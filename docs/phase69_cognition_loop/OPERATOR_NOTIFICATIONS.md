# Operator Notifications

Phase: PH69D
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

Operator notifications translate Hermes research cognition into concise advisory messages. They do not execute trades, mutate runtime, run replay, approve executable truth, or promote claims.

## Notification Classes

| Notification | Priority | Cooldown | Aggregation | Operator Action | Archive Rule | Review Requirement |
|---|---|---|---|---|---|---|
| BLOCKER_ESCALATION | CRITICAL | immediate on state change, then 24 hours | aggregate unchanged blockers into daily digest | decide keep blocked or approve research scope | no archive while blocker active | operator review required for scope movement |
| CONTRADICTION_ESCALATION | HIGH | immediate on new HIGH/CRITICAL contradiction, then 24 hours | group low/medium contradictions into digest | review contradiction state and evidence | archive only after governed resolution trail | operator controls state transition |
| FRONTIER_HOTSPOT | MEDIUM | 72 hours | group related frontier nodes by theme | decide watch-only or proposal review | preserve lineage before archive | operator review before proposal |
| WATCHLIST_ALERT | MEDIUM | 24 hours | group by watchlist and priority movement | review material watchlist change | no archive while active review | operator review for priority escalation |
| DIGEST_READY | LOW | daily or weekly cadence | daily and weekly digests remain separate | review digest action list | digest may list archive candidates only | operator chooses actions |
| STALE_MEMORY | LOW | 7 days | group stale notes by folder/theme | decide retain, refresh, or future archive | link-risk review before archive | operator review before cleanup |
| REVIEW_REQUIRED | HIGH | 24 hours while unresolved | group related review requests by decision type | accept, defer, reject, or scope | preserve decision trail | explicit operator decision required |

## Notification Output Shape

- notification class
- priority
- source watchlist or digest
- reason
- blocked state when relevant
- operator action
- safety reminder

## Outputs

- `notification_count`: `7`
- `escalation_levels`: `4`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69E archive loop planning`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.

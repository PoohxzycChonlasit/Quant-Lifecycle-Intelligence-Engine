# PH69D Operator Notifications

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Research state: PLANNING
Expected next phase: PH69E archive loop planning

## Context

PH69A defined the cognition loop. PH69B defined research watchlists and notification classes. PH69C defined daily and weekly digest planning. PH69D defines the operator notification layer that turns research state into concise advisory review prompts.

## Notifications

| Notification | Priority | Operator Action | Review Requirement |
|---|---|---|---|
| BLOCKER_ESCALATION | CRITICAL | decide keep blocked or approve research scope | operator review required |
| CONTRADICTION_ESCALATION | HIGH | review contradiction state and evidence | operator controls transition |
| FRONTIER_HOTSPOT | MEDIUM | decide watch-only or proposal review | operator review before proposal |
| WATCHLIST_ALERT | MEDIUM | review material watchlist change | operator review for escalation |
| DIGEST_READY | LOW | review digest action list | operator chooses actions |
| STALE_MEMORY | LOW | decide retain, refresh, or future archive | operator review before cleanup |
| REVIEW_REQUIRED | HIGH | accept, defer, reject, or scope | explicit decision required |

## Escalation Levels

| Level | Use |
|---|---|
| LOW | digest-only or stale cognition pressure |
| MEDIUM | material research movement |
| HIGH | contradiction or review decision pressure |
| CRITICAL | blocker or locked truth dependency pressure |

## Outputs

- `notification_count`: `7`
- `escalation_levels`: `4`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69E archive loop planning`

## Safety

- Docs only.
- No runtime reads.
- No replay.
- No execution.
- No bot.
- No executable approval.
- No truth promotion.
- No push.

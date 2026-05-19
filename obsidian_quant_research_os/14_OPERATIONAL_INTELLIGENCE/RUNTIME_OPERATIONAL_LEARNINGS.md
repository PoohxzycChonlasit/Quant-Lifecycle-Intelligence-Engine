# Runtime Operational Learnings

## Purpose

Record operator-facing learnings from Hermes operational runtime without changing trading runtime behavior.

## Current Learnings

- Hermes global CLI can run governed startup and advisory summaries.
- Telegram is notification-only and must not accept commands.
- Daily startup should remain compact-state-first and scoped.
- Operator-facing reports are useful only when they identify next safe research action.

## Cadence Learnings

- Daily startup is appropriate for stale-state detection.
- Frontier review should occur after compact-state load.
- Contradiction carry-forward should happen before proposal promotion.

## Heartbeat Observations

- Heartbeat-style notifications should be advisory and sparse.
- Repeated low-value notifications should be downgraded or removed.

## Governance Notes

- No runtime mutation.
- No replay execution.
- No autonomous strategy evolution.

## Related Links

- [[DAILY_HERMES_WORKFLOW]]
- [[FRONTIER_CONTINUITY_GAPS]]
- [[TELEGRAM_SIGNAL_QUALITY]]

## Timestamp

Added: 2026-05-19 (Phase 26)

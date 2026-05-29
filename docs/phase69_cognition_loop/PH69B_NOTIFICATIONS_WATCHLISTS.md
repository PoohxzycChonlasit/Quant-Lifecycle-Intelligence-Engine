# PH69B Research Notifications and Watchlists

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Research state: PLANNING
Expected next phase: PH69C daily digests

## Context

PH69A defined the Hermes research cognition loop. PH69B defines advisory watchlists and notification types that support operator review without runtime access, execution, executable approval, or truth promotion.

## Watchlist Summary

| Watchlist | Priority | Operator Review | Archive Rule |
|---|---|---|---|
| SESSION_EDGE | HIGH | required for review state and evidence scope | no archive while active review |
| EXECUTABLE | CRITICAL | required for blocker and gate decisions | no archive while blockers active |
| CONTRADICTIONS | HIGH | required for all state transitions | archive only with audit trail |
| FRONTIERS | MEDIUM | required before proposal review | preserve lineage before archive |
| EXTERNAL_RESEARCH | MEDIUM | required for ingestion and dedup scope | archive only after link risk review |
| RUNTIME_MAPPING | HIGH | required for read-only scope decisions | archive only after accepted replacement |

## Notification Summary

| Notification | Priority | Rule |
|---|---|---|
| DAILY_DIGEST | MEDIUM | aggregate active watchlist state every 24 hours |
| WEEKLY_DIGEST | LOW | summarize slow-moving research weekly |
| CONTRADICTION_ALERT | HIGH | alert on contradiction state or pressure change |
| FRONTIER_ALERT | MEDIUM | alert on frontier pressure or contradiction links |
| BLOCKER_ALERT | CRITICAL | alert on executable or governance blocker changes |
| WATCHLIST_PROGRESS | MEDIUM | alert on material progress or readiness change |
| STALE_MEMORY | LOW | alert on unresolved stale cognition |

## Outputs

- `watchlist_count`: `6`
- `notification_count`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69C daily digests`

## Safety

- Docs only.
- No runtime reads.
- No replay.
- No execution.
- No bot.
- No executable approval.
- No truth promotion.
- No push.

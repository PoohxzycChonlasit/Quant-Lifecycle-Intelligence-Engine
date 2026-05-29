# PH69C Daily and Weekly Digest Planning

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Research state: PLANNING
Expected next phase: PH69D operator notifications

## Context

PH69A defined the research cognition loop. PH69B defined watchlists and notification classes. PH69C defines daily and weekly digest models for operator review without runtime access, execution, executable approval, or truth promotion.

## Daily Digest

| Section | Priority | Operator Review | Archive Rule |
|---|---|---|---|
| watchlist changes | MEDIUM | review material deltas | do not archive active watchlist items |
| new contradictions | HIGH | decide review scope | archive only after governed contradiction exit |
| frontier growth | MEDIUM | decide proposal or watch-only | preserve lineage first |
| blockers | CRITICAL | decide keep blocked or scope review | no archive while active |
| stale memory | LOW | decide retain, refresh, or future archive | link-risk review required |
| review progress | MEDIUM | review readiness changes | retain active review records |

## Weekly Digest

| Section | Priority | Operator Review | Archive Rule |
|---|---|---|---|
| research trends | MEDIUM | review strategic pressure | archive only after superseded |
| session-edge status | HIGH | decide continue review or collect more | no archive while REVIEWING |
| executable blockers | CRITICAL | decide evidence scope or keep locked | no archive while LOCKED |
| frontier hotspots | MEDIUM | decide proposal or watch-only | preserve lineage first |
| external research | MEDIUM | review ingestion and dedup pressure | index and link review required |
| archive growth | LOW | approve future archive phase | no moves from digest |
| operator actions | HIGH | accept, defer, reject, or scope | preserve decision trail |

## Outputs

- `daily_sections`: `6`
- `weekly_sections`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69D operator notifications`

## Safety

- Docs only.
- No runtime reads.
- No replay.
- No execution.
- No bot.
- No executable approval.
- No truth promotion.
- No push.

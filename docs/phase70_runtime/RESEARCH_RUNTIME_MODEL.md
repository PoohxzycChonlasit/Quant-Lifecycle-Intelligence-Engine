# Research Runtime Model

Phase: PH70A
Status: READ_ONLY_DESIGN
Runtime state: PLANNING

## Purpose

The Hermes research runtime model defines a planning-only operating loop for Research OS maintenance. It is not a trader, execution engine, replay runner, bot, live system, or runtime mutator.

## Runtime Boundary

Allowed:

- research scheduling design,
- watchlist planning,
- digest planning,
- memory maintenance planning,
- stale scan planning,
- review queue planning,
- notification loop planning,
- archive maintenance planning.

Forbidden:

- runtime repository mutation,
- replay execution,
- bot operation,
- trading,
- executable approval,
- truth promotion,
- archive execution.

## Component Model

| Component | Purpose | Inputs | Outputs | Cadence | Operator Requirement | Blocked States |
|---|---|---|---|---|---|---|
| SCHEDULER | coordinate research-only loop timing | phase docs, watchlist cadence, digest cadence | planned run schedule | daily, weekly, manual | operator approves any future automation | runtime access requested, execution requested |
| WATCH_LOOP | evaluate watchlist state changes | PH69 watchlists, blocker lists, review state | watchlist delta summary | daily or on operator review | operator reviews material changes | active executable blocker, high-link risk |
| DIGEST_LOOP | prepare daily and weekly cognition digests | watchlist deltas, contradictions, frontiers, blockers | digest packet | daily and weekly | operator reviews digest action list | duplicate digest, unresolved critical blocker |
| MEMORY_MAINTENANCE | plan memory hygiene without mutation | memory pressure notes, source lineage, index state | maintenance recommendation | weekly | operator approves any future cleanup | active review, missing provenance |
| STALE_SCAN | identify stale cognition candidates | stale memory, old reviews, inactive watch targets | stale candidate list | weekly | operator decides retain, refresh, or future archive | high-link risk, active contradiction |
| REVIEW_QUEUE | prioritize operator review items | contradictions, blockers, watchlist alerts, digest actions | review queue packet | daily or on escalation | operator decides state or scope | missing reason, active blocker |
| NOTIFICATION_LOOP | plan operator-facing notifications | alerts, digest readiness, review queue | notification packet | on change, daily, weekly | operator receives advisory prompt only | cooldown, duplicate, low actionability |
| ARCHIVE_MAINTENANCE | plan archive eligibility without moving files | archive loop, stale scan, checkpoint/handoff state | archive candidate plan | weekly or phase checkpoint | operator approves future archive phase | active review, high link risk, no freeze state |

## Outputs

- `component_count`: `8`
- `runtime_state`: `PLANNING`
- `top_runtime_gap`: `read-only runtime source contract`
- `expected_next_phase`: `PH70B scheduler planning`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.

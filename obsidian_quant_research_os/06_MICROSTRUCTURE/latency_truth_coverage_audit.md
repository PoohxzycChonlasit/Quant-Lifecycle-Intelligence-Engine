# Latency Truth Coverage Audit v1

Generated: 2026-05-22 10:49 +07:00

Canonical repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Clean run:

- `20260521T133858Z_45768_ed644582`

Ignored stale run:

- `20260521T044143Z_13704_948b4757`

No replay. No paper launch. No S3 promotion.

## Summary

Current evidence has useful timing proxies, but not canonical latency truth.

Existing:

- JSONL envelope `timestamp_utc`
- `decision_timestamp`
- `decision_cycle_started_at`
- `market_evaluation_started_at`
- `market_evaluation_duration_ms`
- `decision_latency_ms`
- `last_orderbook_refresh_at`
- `last_successful_yes_no_book_at`
- `orderbook_snapshot_age_ms_at_decision`
- `market_feed_age_ms`
- nested paper receipt `created_at`
- execution event envelope timestamps for `order_intent_approved`, `order_submit_attempt`, and `paper_fill`

Missing canonical truth:

- `signal_generated_ts`
- `decision_complete_ts`
- `order_intent_ts`
- `order_submit_ts`
- `order_ack_ts`
- `fill_ts`
- `cancel_submit_ts`
- `cancel_ack_ts`

Missing derived truth:

- `signal_to_submit_ms`
- `submit_to_ack_ms`
- `submit_to_fill_ms`
- `cancel_latency_ms`
- `quote_stale_ms`

## Clean-Run Coverage Snapshot

Point-in-time clean-run counts:

- decision events: 8,535
- execution events: 72
- trade_open: 12
- trade_close: 12
- system_health: 10,347
- `order_intent_approved`: 24
- `order_submit_attempt`: 24
- `paper_fill`: 24

Timestamp-like coverage:

- JSONL envelope `timestamp_utc`: 18,978
- `decision_timestamp`: 8,535
- `decision_cycle_started_at`: 8,535
- `market_evaluation_started_at`: 8,535
- `market_evaluation_duration_ms`: 8,535
- `decision_latency_ms`: 8,535
- `last_orderbook_refresh_at`: 8,535
- `last_successful_yes_no_book_at`: 8,523
- `orderbook_snapshot_age_ms_at_decision`: 8,535
- `market_feed_age_ms`: 8,535
- nested receipt `created_at`: 48

## Coverage Matrix

| FIELD | SOURCE | EXISTS? | PROXY? | NEEDED? | NOTES |
|---|---|---:|---:|---:|---|
| `timestamp_utc` | JSONL envelope | Yes | Yes | Keep | Writer timestamp. |
| `decision_timestamp` | decision payload | Yes | Yes | Keep | Best current decision-complete proxy. |
| `decision_complete_ts` | none | No | `decision_timestamp` | Yes | Add canonical name. |
| `decision_cycle_started_at` | decision payload | Yes | Yes | Keep | Cycle-start proxy. |
| `market_evaluation_started_at` | decision payload | Yes | Yes | Keep | Earliest per-market proxy. |
| `signal_generated_ts` | none | No | No | Yes | Needed for real signal-to-submit. |
| `order_intent_ts` | none | No | execution event envelope | Yes | Intent event exists, canonical payload timestamp missing. |
| `order_submit_ts` | none | No | execution event envelope | Yes | Submit event exists, canonical payload timestamp missing. |
| `order_ack_ts` | none | No | No | Yes | Requires live/paper ack boundary. |
| `fill_ts` | none | No | `paper_fill` envelope / receipt `created_at` | Yes | Paper proxy only. |
| `cancel_submit_ts` | none | No | No | Yes | No clean-run cancel lifecycle. |
| `cancel_ack_ts` | none | No | No | Yes | No clean-run cancel lifecycle. |
| `quote_stale_ms` | none | No | decision quote age only | Yes | Need submit/fill quote age. |

## Earliest Latency Insertion Point

Lowest-risk starting point:

- Add canonical timestamps at existing event emission boundaries.

Earliest existing proxy:

- `market_evaluation_started_at`

Best current decision completion proxy:

- `decision_timestamp`

Best current submit proxy:

- `order_submit_attempt` envelope `timestamp_utc`

Best current paper fill proxy:

- `paper_fill` envelope `timestamp_utc`
- nested receipt `created_at`

## Proxy Latency

Can compute proxy only:

- `decision_timestamp - market_evaluation_started_at`
- `order_submit_attempt.timestamp_utc - decision_timestamp`
- `paper_fill.timestamp_utc - order_submit_attempt.timestamp_utc`

Cannot claim:

- true `signal_to_submit_ms`
- true `submit_to_ack_ms`
- true `submit_to_fill_ms`
- true `cancel_latency_ms`

## Quote Age

Decision-time quote age is visible:

- `orderbook_snapshot_age_ms_at_decision`
- `last_orderbook_refresh_at`
- `last_successful_yes_no_book_at`
- `market_feed_age_ms`
- `oracle_age_ms`

Submit/fill quote age is missing:

- `quote_age_ms_at_submit`
- `quote_age_ms_at_fill`
- `quote_stale_ms`

## Fill Delay

Only paper-event proxy is possible.

Missing:

- canonical submit timestamp
- canonical ack timestamp
- canonical fill timestamp
- exchange fill truth
- partial-fill lifecycle
- cancel lifecycle

## Lowest-Risk Observability Path

1. Add canonical payload timestamps at existing emit boundaries:
   - `decision_complete_ts`
   - `order_intent_ts`
   - `order_submit_ts`
   - `fill_ts`
   - later `order_ack_ts`, `cancel_submit_ts`, `cancel_ack_ts`

2. Derive metrics only after canonical fields exist:
   - `signal_to_submit_ms`
   - `submit_to_ack_ms`
   - `submit_to_fill_ms`
   - `cancel_latency_ms`

3. Extend quote lineage:
   - carry quote/snapshot id and `last_orderbook_refresh_at` into submit/fill events
   - compute quote age at submit/fill

4. Preserve paper/live separation:
   - paper fields must remain labelled as simulated/proxy evidence
   - do not treat paper fill latency as live fill truth

## S3 Implication

Status: CAUTION.

No promotion.

Reason: latency truth is not canonical yet; quote staleness and fill delay are proxy-only; cancel latency is absent.

## Safety

- Runtime behavior changed: No
- Live behavior changed: No
- Replay run: No
- Paper launch: No
- Tests run: none; docs-only audit
- Persistent tests: unchanged


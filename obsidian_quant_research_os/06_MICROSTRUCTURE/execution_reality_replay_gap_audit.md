# Execution Reality Replay Gap Audit v1

Generated: 2026-05-22 10:41:27 +07:00

Canonical repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Clean run only:

- `20260521T133858Z_45768_ed644582`

Ignored stale run:

- `20260521T044143Z_13704_948b4757`

No day-level evidence merge. No replay. No paper launch. No S3 promotion.

## Clean-Run Snapshot

Window observed: 2026-05-21T13:39:05Z to 2026-05-22T03:41:00Z.

Run was still active during inspection, so counts are point-in-time.

- trade_open: 11
- trade_close: 11
- TP: 5
- SL: 6
- expiry: 0
- BTC opens: 4
- ETH opens: 7
- execution events: 66
- order_intent_approved: 22
- order_submit_attempt: 22
- paper_fill: 22
- decision events: 8,405
- market snapshots: 7,248

## Latency Truth

Canonical execution timestamp coverage:

- `signal_generated_ts`: 0
- `decision_complete_ts`: 0
- `order_intent_ts`: 0
- `order_submit_ts`: 0
- `order_ack_ts`: 0
- `fill_ts`: 0
- `cancel_submit_ts`: 0
- `cancel_ack_ts`: 0

Derived metric coverage:

- `signal_to_submit_ms`: 0
- `submit_to_ack_ms`: 0
- `submit_to_fill_ms`: 0
- `cancel_latency_ms`: 0
- `quote_stale_ms`: 0

Verdict: current evidence cannot compute execution latency truth. JSONL timestamps and `decision_latency_ms` are useful observability proxies, not canonical execution truth.

## Fill Truth

Present:

- `best_bid_size`
- `best_ask_size`
- `top_bid_depth`
- `top_ask_depth`
- `total_bid_depth_l1_l3`
- `total_ask_depth_l1_l3`
- `orderbook_snapshot_age_ms_at_decision`
- `market_feed_age_ms`

Missing or insufficient:

- queue position
- size ahead
- maker/taker fill model
- real partial-fill lifecycle
- cancel lifecycle
- real fill timestamp
- live fill confirmation
- quote age at submit/fill

Paper receipts show simulated filled size and remaining size, but they do not prove market fill realism.

## Replay Assumption Gaps

Current replay/future replay must treat these as unproven:

- instant fill assumption
- paper fill certainty
- no queue loss
- no liquidity vanish between decision and submit
- no adverse selection model
- no expiry path in clean run
- no cancel latency
- no late-fill-after-cancel truth
- no ghost inventory truth

## Delay Simulation Readiness

- 500ms: not computable
- 1s: not computable
- 2s: weak proxy only
- 4s: weak proxy only

Reason: current evidence lacks canonical submit/fill timestamps, quote lineage at submit/fill, and high-resolution book state around execution.

## Final Derisk Realism

Final derisk remains unproven because current clean-run evidence lacks:

- cancel submit/ack timestamps
- cancel failure/reject events
- late fill after cancel
- expiry settlement evidence
- ghost inventory detection
- live reconciliation truth
- final-derisk fill realism near hard close

## Executable EV Blockers

Executable EV cannot be claimed until these are present:

1. Canonical execution timestamps from signal through fill/cancel.
2. Derived latency metrics.
3. Quote lineage from decision to submit/fill.
4. Quote age at submit/fill.
5. Queue and partial-fill truth.
6. Cancel and late-fill truth.
7. Expiry and final-derisk truth.

## Offline Roadmap

Recommended sequence:

1. Execution event schema audit for clean run.
2. Quote lineage audit by candidate/execution/replay ids.
3. Delay sensitivity design for 500ms, 1s, 2s, 4s.
4. Fill realism field design: queue risk, partial fill, liquidity vanish, adverse selection.
5. Final derisk evidence design: cancel latency, late fills, expiry, ghost inventory.

Do not run replay until fields and lineage are defined.

## S3 Implication

Status: CAUTION.

No promotion.

Clean evidence is strong enough for the next read-only execution-reality design audit, but not enough for executable EV or S3 promotion.

## Safety

- Runtime behavior changed: No
- Live behavior changed: No
- Runtime code modified: No
- Strategy/risk/execution/live config modified: No
- Replay run: No
- Paper launch: No
- Tests run: none; docs-only audit
- Persistent tests: unchanged


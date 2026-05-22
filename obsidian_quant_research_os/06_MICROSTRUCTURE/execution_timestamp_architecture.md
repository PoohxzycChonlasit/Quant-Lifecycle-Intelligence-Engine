# Execution Timestamp Architecture Blueprint v1

Generated: 2026-05-22

Canonical repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Scope: design-only architecture for a future canonical execution timestamp layer.

Runtime behavior changed: No.
Live behavior changed: No.
Replay execution: No.
Paper launch: No.
S3 promotion: No.

## Purpose

Latency audits showed that proxy timestamps exist, but canonical execution timestamps do not. This blueprint defines the future timestamp layer before implementation.

## Canonical Field Graph

```mermaid
flowchart LR
    S["signal_generated_ts"] --> D["decision_complete_ts"]
    D --> I["order_intent_ts"]
    I --> SUB["order_submit_ts"]
    SUB --> ACK["order_ack_ts"]
    ACK --> FILL["fill_ts"]
    SUB --> CXS["cancel_submit_ts"]
    CXS --> CXA["cancel_ack_ts"]

    S --> M1["signal_to_submit_ms"]
    SUB --> M1
    SUB --> M2["submit_to_ack_ms"]
    ACK --> M2
    SUB --> M3["submit_to_fill_ms"]
    FILL --> M3
    CXS --> M4["cancel_latency_ms"]
    CXA --> M4
```

## Field Mapping

| Field | Producer | Event Type | JSONL Destination | Future Metric |
|---|---|---|---|---|
| `signal_generated_ts` | signal/candidate boundary | future signal/candidate event | `decision_log` or future `signal_log` | `signal_to_submit_ms` |
| `decision_complete_ts` | decision emit | `decision` | `decision_log` | decision-to-intent, signal-to-submit input |
| `order_intent_ts` | order intent approval | `order_intent_approved` | `execution_log` | intent-to-submit |
| `order_submit_ts` | submit attempt | `order_submit_attempt` | `execution_log` | signal-to-submit, submit-to-ack, submit-to-fill |
| `order_ack_ts` | paper/live ack | `paper_ack` / `live_order_submitted` | `execution_log` | `submit_to_ack_ms` |
| `fill_ts` | paper/live fill | `paper_fill` / future `live_fill` | `execution_log`, `trade_journal` | `submit_to_fill_ms` |
| `cancel_submit_ts` | cancel request | `cancel_submit_attempt` | `execution_log` | `cancel_latency_ms` |
| `cancel_ack_ts` | cancel response | `cancel_ack` / `cancel_failed` | `execution_log` | `cancel_latency_ms` |

## Derived Metrics

- `signal_to_submit_ms = order_submit_ts - signal_generated_ts`
- `submit_to_ack_ms = order_ack_ts - order_submit_ts`
- `submit_to_fill_ms = fill_ts - order_submit_ts`
- `cancel_latency_ms = cancel_ack_ts - cancel_submit_ts`
- `quote_stale_ms = max(quote_age_ms_at_submit, quote_age_ms_at_fill)`

Derived metrics must be emitted only when source fields and lineage match. Missing fields should produce `NOT_COMPUTABLE`, never zero.

## Insertion Points

- Decision emit: add `decision_complete_ts`.
- Signal/candidate creation: add `signal_generated_ts`.
- Order intent approval: add `order_intent_ts`.
- Submit attempt: add `order_submit_ts`.
- Paper fill: add simulated `order_ack_ts` and `fill_ts`.
- Future live ack: add live `order_ack_ts` from CLOB response.
- Future live fill: add `fill_ts` only from fill/reconciliation evidence.
- Future cancel: add `cancel_submit_ts`, `cancel_ack_ts`, cancel reject/timeout classification.

## Dependency Graph

```mermaid
flowchart TD
    P0["Phase 0: Contract freeze"] --> P1["Phase 1: Decision/intent/submit timestamps"]
    P1 --> P2["Phase 2: Paper simulated ack/fill timestamps"]
    P2 --> P3["Phase 3: Paper proxy derived metrics"]
    P1 --> P4["Phase 4: Quote lineage at submit"]
    P2 --> P5["Phase 5: Quote lineage at fill"]
    P4 --> P6["Phase 6: quote_stale_ms"]
    P5 --> P6
    P1 --> P7["Phase 7: Future live ack"]
    P7 --> P8["Phase 8: Future live fill"]
    P8 --> P9["Phase 9: Live latency truth"]
    P7 --> P10["Phase 10: Future cancel timestamps"]
    P10 --> P11["Phase 11: cancel latency and late-fill truth"]
```

## Implementation Phases

Design-only sequence:

1. Contract freeze: document canonical names and provenance labels.
2. Low-risk paper observability: add `decision_complete_ts`, `order_intent_ts`, `order_submit_ts`.
3. Paper simulated ack/fill: add simulated `order_ack_ts`, `fill_ts`, `ack_source=paper_simulated`, `fill_source=paper_simulated`.
4. Derived paper proxy metrics: compute only after raw timestamps exist.
5. Quote lineage: carry quote/snapshot id and book refresh timestamp into submit/fill.
6. Future live truth: separate CLOB ack from live fill/reconciliation.
7. Future cancel truth: add cancel timestamps, reject/timeout, and late-fill flags.

## Paper vs Live Separation

Paper:

- `latency_truth_class=SIMULATED_PROXY`
- `ack_source=paper_simulated`
- `fill_source=paper_simulated`

Live:

- `latency_truth_class=LIVE_OBSERVED`
- `ack_source=clob_response`
- `fill_source=clob_fill_or_reconcile`

Rules:

- Paper fill timing is never live fill truth.
- Live submit ack is never fill truth.
- Live fill needs fill or reconciliation evidence.
- Cancel truth must separate submit, ack, reject, timeout, and late fill.

## Proxy vs Truth Separation

Proxy fields:

- JSONL envelope `timestamp_utc`
- `decision_timestamp`
- `decision_latency_ms`
- receipt `created_at`
- paper `fill_ts`

Truth fields:

- live `order_ack_ts` from CLOB response
- live `fill_ts` from fill/reconciliation
- live `cancel_ack_ts` from cancel response

Recommended classification:

- `latency_truth_class`: `PROXY`, `SIMULATED_PROXY`, `LIVE_OBSERVED`, `UNKNOWN`

## Future Replay Compatibility

Replay should consume:

1. Canonical truth fields with matching lineage.
2. Simulated paper fields only in proxy mode.
3. Existing proxies only when explicitly requested.

Replay must require:

- `candidate_trace_id` or `execution_trace_id`
- `paper_trade_replay_key`
- quote lineage at submit/fill before `quote_stale_ms`
- metric provenance beside every derived metric

## Lowest-Risk Path

1. Add canonical timestamps to existing payloads only.
2. Add source/provenance labels.
3. Add regression tests for payload shape.
4. Add derived metrics after raw timestamps stabilize.
5. Add quote lineage after timestamp layer exists.
6. Keep live ack/fill/cancel truth separate from paper simulation.

## S3 Implication

Status: CAUTION.

No promotion. This is an architecture blueprint only; canonical execution timestamps are not implemented yet.

## Safety

- Runtime behavior changed: No
- Live behavior changed: No
- Runtime code modified: No
- Strategy/risk/execution/live config modified: No
- Replay run: No
- Paper launch: No
- Tests run: none; blueprint-only documentation
- Persistent tests: unchanged


# Execution Timestamp Contract v1

Generated: 2026-05-22

Canonical repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Scope: design/spec contract freeze for future execution timestamp observability.

Runtime behavior changed: No.
Live behavior changed: No.
Replay execution: No.
Paper launch: No.
S3 promotion: No.

## Purpose

Freeze timestamp field names, semantics, allowed emitters, truth labels, provenance requirements, derived metric rules, fail-soft behavior, JSONL compatibility, and tests required before implementation.

This is not an implementation.

## Canonical Fields

All canonical timestamps must be ISO-8601 UTC strings with `Z` suffix when emitted.

| Field | Meaning | Allowed Event Types |
|---|---|---|
| `signal_generated_ts` | Side-specific signal/candidate first becomes available for decision evaluation. | `decision`, future `signal_generated`, future `candidate_generated` |
| `decision_complete_ts` | Final decision payload is complete and ready to emit. | `decision` |
| `order_intent_ts` | Order intent approved and execution context allowed to proceed. | `order_intent_approved` |
| `order_submit_ts` | Submit attempt begins, immediately before simulated paper submit or live client submit. | `order_submit_attempt` |
| `order_ack_ts` | Submit acknowledgement is available. Paper ack is simulated; live ack is CLOB response time. | `paper_ack`, `paper_fill`, `live_order_submitted`, `order_submit_failed` when known |
| `fill_ts` | Fill observed. Paper fill is simulated; live fill must come from fill/reconciliation evidence. | `paper_fill`, future `live_fill`, future `position_reconciled_fill`, `trade_open`, `trade_close` when backed by fill evidence |
| `cancel_submit_ts` | Cancel request begins. | `cancel_submit_attempt` |
| `cancel_ack_ts` | Cancel result known: success, reject, failure, or timeout classification. | `cancel_ack`, `cancel_failed`, `cancel_rejected`, `cancel_timeout` |

## Truth Labels

Allowed values:

- `paper_simulated`
- `live_observed`
- `proxy`
- `unknown`

Semantics:

- `paper_simulated`: local paper/simulated event boundary.
- `live_observed`: live CLOB response, live fill/reconciliation, or live cancel response.
- `proxy`: useful timing field that is not canonical execution truth.
- `unknown`: timestamp source unavailable or not trustworthy.

Rules:

- No fake live timestamps.
- Paper simulated timestamps must be labelled `paper_simulated`.
- Proxy fields must not be relabelled as `live_observed`.
- Unknown values stay null or labelled `unknown`.

## Required Provenance Fields

Every event emitting canonical timestamp fields should emit:

- `timestamp_source`
- `latency_truth_level`
- `quote_lineage_id`
- `paper_trade_replay_key`

Definitions:

- `timestamp_source`: source boundary such as `decision_emit`, `order_submit_attempt`, `paper_fill_emit`, `clob_response`, `reconciliation_fill`, `cancel_response`.
- `latency_truth_level`: one of `paper_simulated`, `live_observed`, `proxy`, `unknown`.
- `quote_lineage_id`: stable id linking decision quote/snapshot to submit/fill quote state. May be null before quote-lineage phase.
- `paper_trade_replay_key`: existing replay identity. Preserve when available.

## Derived Metrics Allowed Later

Derived metrics must remain null until required fields exist and lineage is valid.

| Metric | Formula |
|---|---|
| `signal_to_submit_ms` | `order_submit_ts - signal_generated_ts` |
| `submit_to_ack_ms` | `order_ack_ts - order_submit_ts` |
| `submit_to_fill_ms` | `fill_ts - order_submit_ts` |
| `cancel_latency_ms` | `cancel_ack_ts - cancel_submit_ts` |
| `quote_stale_ms` | max quote age at submit/fill from quote lineage |

Metric provenance rules:

- paper-derived metrics: `paper_simulated`
- live-derived metrics: `live_observed`
- proxy-derived metrics: `proxy`
- mixed labels downgrade to the least truthful label

## Fail-Soft Rules

- Missing field must not break runtime.
- Missing provenance must not break runtime.
- No fake live timestamps.
- Paper simulated timestamps must be labelled.
- Derived metrics must remain null until required fields exist.
- Derived metrics must never default to `0` when fields are missing.
- Derived metrics remain null on unparsable timestamps, reversed timestamp order, or lineage mismatch.
- Unknown source must be labelled `unknown` or left null.
- Logging failures remain fail-soft.

## JSONL Compatibility

- Backward compatible.
- Additive only.
- No field renames.
- No deletion of proxy fields.
- No historical rewrite.
- Existing readers must tolerate missing canonical fields.
- New readers must treat missing canonical fields as `NOT_COMPUTABLE`.
- Historical proxy timestamps must not be upgraded to canonical truth by offline tools.

## Tests Required Before Implementation

Before implementation, add:

1. Payload shape tests:
   - decision emits `decision_complete_ts`.
   - order intent emits `order_intent_ts`.
   - submit emits `order_submit_ts`.
   - paper fill emits labelled `order_ack_ts` and `fill_ts`.

2. Missing field fail-soft tests:
   - missing timestamps leave derived metrics null.
   - missing quote lineage leaves `quote_stale_ms` null.

3. Paper/live label tests:
   - paper uses `paper_simulated`.
   - proxies use `proxy`.
   - paper fields cannot be labelled `live_observed`.

4. Derived metric null tests:
   - lineage mismatch -> null.
   - unparsable timestamp -> null.
   - reversed timestamp order -> null.

5. JSONL compatibility tests:
   - historical payloads without canonical fields still parse.
   - new fields are additive.
   - `paper_trade_replay_key` remains unchanged.

## Implementation Boundary

Lowest-risk future sequence:

1. Add raw canonical timestamp fields at existing emit boundaries.
2. Add provenance labels.
3. Add payload-shape and fail-soft tests.
4. Add derived metrics after raw fields are stable.
5. Add quote lineage after timestamp layer exists.

Do not change strategy, risk sizing, execution policy, order placement behavior, thresholds, live config, wallet behavior, or replay behavior without explicit scope.

## S3 Implication

S3 status: CAUTION.

No promotion. The contract freezes future observability shape only.

## Safety

- Runtime behavior changed: No
- Live behavior changed: No
- Runtime code modified: No
- Strategy/risk/execution/live config modified: No
- Replay run: No
- Paper launch: No
- Tests run: none; design/spec only
- Persistent tests: unchanged


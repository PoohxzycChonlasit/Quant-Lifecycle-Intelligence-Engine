# Lifecycle Intelligence

## Purpose

Synthesize offline replay evidence about the EV candidate lifecycle — from market snapshot
through decision, risk, execution, and trade journal — to identify where observability
breaks down and what research must precede any live-path claims.

## Evidence / Source

- `runtime/research_state/latest_research_state.md` (generated 2026-05-11T04:48:52Z)
- `04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
- `CURRENT_PROJECT_STATUS.md` (Polymarket engine, updated 2026-05-15)

## Confidence

Medium for observability structure. Low for any performance claims. All lifecycle
stages below reflect offline replay evidence only — no profitability or live-readiness claim.

## Uncertainty

- 0 confirmed DIRECT identity candidates across 961 schema-compatible candidates.
- EV, probability, and fair-value fields are effectively invisible in replay output.
- No risk-layer events are observable in current JSONL evidence.
- Lifecycle replay maturity: `PARTIAL_DIRECT_TRUTH`.

## Related Links

- [[REPLAY_EVIDENCE_CLASSIFICATION]]
- [[HYPOTHESES]]
- [[FACTS]]
- [[MARKET_MICROSTRUCTURE_INDEX]]
- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Lifecycle Stage Map

```
market_snapshot
  └─ decision_log  ← EV / probability / fair-value evaluation
       └─ risk_log  ← risk approval / block
            └─ execution_log  ← order intent / submit / fill / fail
                 └─ trade_journal  ← terminal execution state
```

---

## Key Findings (WEAK_SIGNAL — requires replay validation)

### EV/Probability Blindness

- WEAK_SIGNAL: EV, probability, and fair-value fields are absent in 892/961 candidates
  (`BLOCKED_BEFORE_RISK`, `EV_NOT_VISIBLE=1.0`).
- Dominant pre-risk block cause: `EV_NOT_VISIBLE` (100% of blocked candidates).
- `MODEL_NOT_ATTEMPTED=848`, `BLOCKED_BEFORE_MODEL=104`, `MODEL_ATTEMPTED_OUTPUT_MISSING=9`.
- 0 candidates have serialized model output visibility.
- This is NOT evidence that EV is uncomputed — it is evidence that EV is not serialized
  into JSONL output in a way the replay tools can observe.

### Identity Continuity Gap

- `candidate_trace_id` missing from 961/961 candidates (all producers).
- `parent_candidate_trace_id` missing from 961/961 candidates.
- DIRECT identity is impossible under current schema.
- STRONG identity is blocked for 182/961 candidates by missing `token_id`, `condition_id`, `side`.
- Dominant model attempt gate: `IDENTITY_CONFIDENCE_GATE=909/961`.

### Risk Layer Invisibility

- `risk_log`: no `candidate_trace_id`, `market_key`, `lifecycle_phase`, or `risk_state` for any candidate.
- `risk_reachability_rate=0.0`, `risk_serialization_visibility_rate=0.0`.
- `decision_to_risk_boundary_counts`: BLOCKED_BEFORE_RISK=892, NO_DECISION_EVIDENCE=69.
- This does not prove risk evaluation failed — it proves risk layer events are not observable.

### Lifecycle Phase Bottleneck

- Latest research state: `replay_truth_maturity=PARTIAL_DIRECT_TRUTH`.
- `direct_field_rate=0.6176`, `proxy_field_rate=0.5`.
- Top lifecycle bottleneck: `ACTIVE_INVENTORY_TRADING=3` (from run 2026-05-11).
- Top candidate loss reasons: `candidate_blocked_before_ev=3`, `missed_starter_candidates=0`.

### No-Entry Root Cause (Scoped Run 2026-05-15)

- Run `20260515T143223Z_22760_1b6c0b35` scoped continuity: `PASS`.
- Primary no-entry root cause: `cutoff` / `time_unsafe`.
- Secondary: `risk_plan_zero`.
- Execution is NOT the root cause for this run — no entry passed cutoff/risk into a true
  submit/fill/cancel attempt.
- Orderbook/liquidity was not the primary blocker (orderbook unavailable/stale counts = 0).

### EV Candidate Lifecycle Trace

- `avg_ev_lifecycle_visibility_score=0.0` across 961 candidates.
- `avg_continuity_survival_rate=0.0`.
- `dominant_ev_trace_break_phase=NO_EV_VISIBLE`.
- `lifecycle_observability_quality=EV_TRACE_BLIND`.
- `dominant_missing_producer=decision_log`.
- `dominant_cross_run_ev_failure=field_not_emitted`.

---

## Current Blind Spots

From `latest_research_state.md`:

- `mfe_mae_support` — MFE/MAE candidate path evidence not yet available
- `reload_unload_truth` — inventory reload/unload truth not observable
- `final_derisk_truth` — final de-risk truth not observable
- `real_inventory_execution_readiness` — execution readiness not confirmed

---

## Research Priority

1. Emit `candidate_trace_id` and `parent_candidate_trace_id` fields at each producer stage
   to enable DIRECT identity tracking (does NOT change trading behavior).
2. Serialize EV/probability/fair-value into decision_log JSONL output for replay visibility.
3. Emit basic risk_log fields (`candidate_trace_id`, `risk_state`, `market_key`) after
   risk-layer evaluation.
4. Collect MFE/MAE evidence before making inventory replay claims.

All items above are observability improvements only. None authorize runtime changes.

---

## Safety Confirmation

- FACTS.md not modified: Yes
- Replay jobs executed: No
- Runtime behavior changed: No
- Live behavior changed: No
- Profitability claimed: No
- Live readiness claimed: No

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)

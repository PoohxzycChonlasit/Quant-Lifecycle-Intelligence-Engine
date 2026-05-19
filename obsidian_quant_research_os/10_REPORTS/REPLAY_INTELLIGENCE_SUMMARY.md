# Replay Intelligence Summary

## Purpose

Index and summarize the replay result evidence collected from the Polymarket
5M BTC/ETH system as of Phase 25A consolidation. This is the authoritative
replay intelligence index for the Obsidian vault.

## Evidence / Source

- `hermes_research_worker/runtime/reports/` — 44 result files
- `hermes_research_worker/runtime/research_state/latest_research_state.md`
- `04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
- Hermes Replay Result Intake skill output (2026-05-18 23:17:02)

## Confidence

Low-medium. Result classification reflects structured replay output but none
of the SUPPORTS findings have reached REPLAY_VALIDATED tier — evidence remains
at WEAK_SIGNAL without operator review and OOS validation.

## Uncertainty

- No operator review has been completed on any of the 44 results.
- No OOS validation of any SUPPORTS finding.
- CONTRADICTS findings are the dominant classification — signals are
  inconsistent or not separating at current thresholds.
- EV/probability fields were absent in 892/961 candidates — core blindspot.

## Related Links

- [[LIFECYCLE_INTELLIGENCE]]
- [[REPLAY_EVIDENCE_CLASSIFICATION]]
- [[HYPOTHESES]]
- [[NON_EDGE]]
- [[CONTRADICTION_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Result Count Summary

| Classification | Count | Share |
|---|---|---|
| SUPPORTS | 9 | 20% |
| CONTRADICTS | 12 | 27% |
| INCONCLUSIVE | 16 | 36% |
| NEEDS_REVIEW | 7 | 16% |
| **Total** | **44** | 100% |

**Pattern**: Contradictions dominant. Inconclusive plurality. Caution advised
before acting on any SUPPORTS finding.

---

## Key Replay Finding: EV Blindness

This is the single most important finding from all 44 results:

- `avg_ev_lifecycle_visibility_score = 0.0`
- `dominant_ev_trace_break_phase = NO_EV_VISIBLE`
- EV/probability fields absent in **892 of 961 candidates**
- `candidate_trace_id` not emitted — cannot link regime to outcome
- 0 DIRECT identity candidates (0 of 961)

**Implication**: The replay corpus is structurally unable to test EV-based
hypotheses until EV fields are serialized to JSONL. All EV-related SUPPORTS
and CONTRADICTS findings should be treated as INCONCLUSIVE pending field
serialization.

---

## No-Entry Root Cause (2026-05-15 Scoped Run)

Run ID: `20260515T143223Z_22760_1b6c0b35`

| Cause | Classification |
|---|---|
| `cutoff` / `time_unsafe` | Primary blocker |
| `risk_plan_zero` | Secondary blocker |
| Orderbook / liquidity | Not primary |
| Execution path | Not root cause |

EV/probability evaluation reached analysis stage before being gated by risk.
This does NOT authorize cutoff loosening — evidence is insufficient.

---

## No-Entry Root Cause (2026-05-11 Dataset)

| Pre-risk block cause | Count | Share |
|---|---|---|
| `ORDERBOOK_NOT_READY` | 175 / 892 | 19.6% |
| `CUTOFF_OR_TIME_BLOCK` | 43 / 892 | 4.8% |
| `SPREAD_NOT_EXECUTABLE` | 1 / 892 | 0.1% |

Microstructure is a secondary contributor. EV/identity gaps dominate.

---

## Replay Corpus Gaps

| Gap | Impact |
|---|---|
| EV/probability fields not in JSONL | Cannot test EV hypotheses |
| `candidate_trace_id` missing | Cannot link candidate to outcome |
| `liquidity_state` absent from 582/961 decision_log events | Liquidity research incomplete |
| `mfe_mae_support = false` | Max favorable/adverse excursion unknown |
| `reload_unload_truth = false` | Reload/unload opportunity invisible |
| `final_derisk_truth = false` | Final de-risk execution path unknown |
| `risk_reachability_rate = 0` | Risk layer never reached in replay |

---

## Next Review Priority

First result for operator review:

- **RR-001**: `runtime/reports/candidate_path_observability_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json`
- Classification: NEEDS_REVIEW
- Action: Operator reads and classifies before any hypothesis promotion

---

## Promotion Gate (Not Yet Met)

For any SUPPORTS finding to advance beyond WEAK_SIGNAL:

1. Operator reads the raw result file
2. Classification confirmed correct
3. No obvious contradiction in the same corpus
4. Separate operator approval for FACT_CANDIDATE promotion

**Current status**: 0 findings have cleared the promotion gate.
**FACTS.md has not been modified.**

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)

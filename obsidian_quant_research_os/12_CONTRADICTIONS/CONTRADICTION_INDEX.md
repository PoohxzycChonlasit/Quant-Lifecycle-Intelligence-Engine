# Contradiction Index

## Purpose

Track contradictory evidence and unresolved conflicts in the Polymarket 5M
BTC/ETH research corpus. This index prevents hypothesis over-promotion and
flags areas where signals are inconsistent.

## Evidence / Source

- `hermes_research_worker/runtime/reports/` — 44 result files, 12 classified CONTRADICTS
- `04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
- `10_REPORTS/REPLAY_INTELLIGENCE_SUMMARY.md`
- Hermes background runtime contradiction monitoring (passive, event-log based)

## Confidence

Low. Contradiction detection is passive (replay classification only).
AI-assisted contradiction detection is not yet enabled.

## Uncertainty

- Specific content of 12 CONTRADICTS result files has not been operator-reviewed.
- Some apparent contradictions may resolve with additional context or data.
- EV-related contradictions may be artifacts of missing field serialization,
  not genuine signal conflicts.

## Related Links

- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[HYPOTHESES]]
- [[NON_EDGE]]
- [[FACTS]]
- [[LIFECYCLE_INTELLIGENCE]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Contradiction Count Summary

| Source | Count |
|---|---|
| Replay result files classified CONTRADICTS | 12 |
| NEEDS_REVIEW (potential contradictions) | 7 |
| AI-assisted detections | 0 (not yet enabled) |

---

## Known Contradiction Areas

### EV / Probability Signal Contradictions

- **Area**: EV threshold separating edge from no-edge
- **Status**: Cannot assess — EV fields absent from 892/961 candidates
- **Risk**: Any apparent EV contradiction may be a data artifact, not a real signal conflict
- **Resolution needed**: Serialize EV/probability fields to JSONL; re-run analysis

### Timing / Cutoff Contradictions

- **Area**: Whether cutoff is a true blocker or a coincident filter
- **Status**: WEAK_SIGNAL — 2026-05-15 run shows `cutoff/time_unsafe` as primary
  no-entry blocker, but this is a single scoped run
- **Potential contradiction**: If cutoff is loosened and no-entry persists, the
  timing theory is contradicted
- **Resolution needed**: Multiple session analysis across different time windows

### Orderbook Availability Contradictions

- **Area**: Whether `ORDERBOOK_NOT_READY` is a real blocker or a transient artifact
- **Status**: Fixed on 2026-05-07 but the 2026-05-11 replay still shows 175/892
  blocked by `ORDERBOOK_NOT_READY` (19.6%)
- **Potential contradiction**: Fix is reported complete but old dataset still shows high rate
- **Resolution needed**: Confirm fix is applied; collect new session data

### Risk Layer Visibility

- **Area**: Whether risk layer ever fires under any conditions
- **Contradiction**: `risk_reachability_rate = 0` — risk layer never reached in replay
  corpus, yet `risk_plan_zero` is secondary no-entry cause in 2026-05-15 run
- **Status**: These two facts are structurally inconsistent — needs investigation
- **Resolution needed**: Confirm whether `risk_plan_zero` occurs before or after
  risk layer; clarify event ordering

---

## Contradiction Monitoring (Hermes)

Hermes background runtime monitors for stale state and contradiction candidates
via passive event-log analysis (1-hour cadence).

**Current mode**: Passive (event-log based scan only)
**AI-assisted detection**: Not yet enabled
**Alert mechanism**: Stale-state check logs to `HERMES_RUNTIME_STATE.json`

To enable AI-assisted contradiction monitoring: requires operator approval and
Ollama/Qwen3 task integration (not yet authorized).

---

## Governance Rules for Contradictions

- A contradiction does NOT automatically demote a FACT.
- A contradiction DOES block FACT_CANDIDATE promotion.
- Contradictions must be listed explicitly in any promotion review.
- An operator must review and resolve (or accept) a contradiction before
  any affected hypothesis advances.
- Contradictions are never auto-resolved by Hermes.

---

## Next Operator Action

1. Read `RR-001` through `RR-012` (CONTRADICTS results) in `runtime/reports/`
2. Classify whether each contradiction is:
   - Data artifact (EV/field missing → not a real signal conflict)
   - Genuine signal conflict (same conditions, different outcomes)
   - Scope mismatch (different runs, conditions not comparable)
3. Record resolution or block status here before any promotion pipeline proceeds.

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
